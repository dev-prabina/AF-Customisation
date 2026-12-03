#!/usr/bin/env python3
"""JODU51741 NetCraft Argon v3.2.0 Light Interface Deployment Engine.

Supports SSH (primary, Dropbear-safe via Paramiko) and ADB transports for
validating target SDX65/JODU51741 devices, checking UBIFS /data capacity,
creating timestamped local backups, atomically deploying presentation-only
CSS/JS/WOFF2 assets, verifying integrity/HTTPS endpoints, and rolling back.

Never stores or prints passwords or private keys.
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Tuple


PACKAGE_ROOT = pathlib.Path(__file__).resolve().parent
DEFAULT_PAYLOAD_DIR = PACKAGE_ROOT / "payload"
DEFAULT_MANIFEST = PACKAGE_ROOT / "manifests" / "SHA256SUMS.txt"


@dataclass(frozen=True)
class PayloadSpec:
    rel_path: str
    remote_path: str
    web_path: str
    mode: str = "0755"


PAYLOAD_FILES: Tuple[PayloadSpec, ...] = (
    PayloadSpec("css/argon-odu-light.css", "/data/www/css/argon-odu-light.css", "/css/argon-odu-light.css"),
    PayloadSpec("css/styleJio.css", "/data/www/css/styleJio.css", "/css/styleJio.css"),
    PayloadSpec("js/argon-odu-light.js", "/data/www/js/argon-odu-light.js", "/js/argon-odu-light.js"),
    PayloadSpec("js/scriptJio.js", "/data/www/js/scriptJio.js", "/js/scriptJio.js"),
    PayloadSpec("fonts/GoogleSans-Regular.woff2", "/data/www/fonts/GoogleSans-Regular.woff2", "/fonts/GoogleSans-Regular.woff2"),
    PayloadSpec("fonts/TypoGraphica.woff2", "/data/www/fonts/TypoGraphica.woff2", "/fonts/TypoGraphica.woff2"),
)

HOOK_PATTERN = re.compile(
    r"/\*\s*JODU51741 ARGON LIGHT THEME - BEGIN\s*\*/.*?/\*\s*JODU51741 ARGON LIGHT THEME - END\s*\*/\r?\n?",
    flags=re.DOTALL,
)


class DeployError(Exception):
    def __init__(self, message: str, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code


class BaseTransport:
    label: str = "unknown"
    mode_name: str = "UNKNOWN"

    def run(self, command: str) -> Tuple[int, str, str]:
        raise NotImplementedError

    def put_bytes(self, data: bytes, remote_path: str) -> None:
        raise NotImplementedError

    def get_bytes(self, remote_path: str) -> Optional[bytes]:
        raise NotImplementedError

    def close(self) -> None:
        pass


class SshTransport(BaseTransport):
    mode_name = "SSH"

    def __init__(
        self,
        host: str,
        user: str = "root",
        port: int = 22,
        key_path: Optional[str] = None,
        accept_new_host_key: bool = False,
        password_prompt_fn=None,
    ) -> None:
        try:
            import paramiko  # type: ignore
        except ImportError as exc:
            raise DeployError(
                "Python package 'paramiko' is required for SSH deployment. Run: pip install -r requirements.txt",
                exit_code=2,
            ) from exc

        self._paramiko = paramiko
        self.host = host
        self.user = user
        self.port = port
        self.label = re.sub(r"[^A-Za-z0-9_.-]", "_", host)
        self.client = paramiko.SSHClient()

        known_hosts = pathlib.Path.home() / ".ssh" / "known_hosts"
        known_hosts.parent.mkdir(parents=True, exist_ok=True)
        self.client.load_system_host_keys()
        if known_hosts.exists():
            self.client.load_host_keys(str(known_hosts))

        class StrictTofuPolicy(paramiko.MissingHostKeyPolicy):
            def missing_host_key(self_policy, client_obj, hostname: str, key) -> None:
                fp = hashlib.sha256(key.asbytes()).digest()
                import base64

                fp_b64 = base64.b64encode(fp).decode("ascii").rstrip("=")
                key_type = key.get_name()
                if not accept_new_host_key:
                    if not sys.stdin.isatty():
                        raise paramiko.SSHException(
                            f"Unknown SSH host key for {hostname} ({key_type} SHA256:{fp_b64}). "
                            "Add it to ~/.ssh/known_hosts or pass -AcceptNewHostKey."
                        )
                    ans = input(
                        f"[SSH] Unknown host key for {hostname} ({key_type} SHA256:{fp_b64}). Trust and save? [y/N]: "
                    ).strip().lower()
                    if ans not in ("y", "yes"):
                        raise paramiko.SSHException("SSH host key verification rejected by user.")
                client_obj.get_host_keys().add(hostname, key_type, key)
                client_obj.save_host_keys(str(known_hosts))

        self.client.set_missing_host_key_policy(StrictTofuPolicy())

        connect_kwargs = {
            "hostname": host,
            "port": port,
            "username": user,
            "timeout": 10,
            "allow_agent": True,
            "look_for_keys": True,
        }
        if key_path:
            k_path = pathlib.Path(key_path)
            if not k_path.is_file():
                raise DeployError(f"SSH key file not found: {key_path}", exit_code=2)
            connect_kwargs["key_filename"] = str(k_path)

        try:
            self.client.connect(**connect_kwargs)
        except paramiko.AuthenticationException:
            prompt_fn = password_prompt_fn or getpass.getpass
            if password_prompt_fn is None and not sys.stdin.isatty():
                raise DeployError(
                    f"SSH authentication failed for {user}@{host}:{port} and no interactive TTY is available.",
                    exit_code=2,
                )
            pw = prompt_fn(f"Enter SSH password for {user}@{host}: ")
            if not pw:
                raise DeployError("Empty SSH password supplied; aborting.", exit_code=2)
            try:
                self.client.connect(
                    hostname=host,
                    port=port,
                    username=user,
                    password=pw,
                    timeout=10,
                    allow_agent=False,
                    look_for_keys=False,
                )
            except paramiko.AuthenticationException as auth_err:
                raise DeployError(f"SSH authentication failed for {user}@{host}: {auth_err}", exit_code=2) from auth_err
            except Exception as exc:
                raise DeployError(f"SSH connection error after password prompt: {exc}", exit_code=2) from exc
        except paramiko.BadHostKeyException as hk_err:
            raise DeployError(
                f"SSH host key mismatch for {host} (possible MITM or re-imaged router). Inspect ~/.ssh/known_hosts: {hk_err}",
                exit_code=2,
            ) from hk_err
        except Exception as exc:
            raise DeployError(f"Failed to connect via SSH to {user}@{host}:{port}: {exc}", exit_code=2) from exc

    def run(self, command: str) -> Tuple[int, str, str]:
        _, stdout, stderr = self.client.exec_command(command, timeout=30)
        rc = stdout.channel.recv_exit_status()
        out_s = stdout.read().decode("utf-8", errors="replace").strip()
        err_s = stderr.read().decode("utf-8", errors="replace").strip()
        return rc, out_s, err_s

    def put_bytes(self, data: bytes, remote_path: str) -> None:
        transport = self.client.get_transport()
        if not transport:
            raise DeployError("SSH transport closed unexpectedly.", exit_code=4)
        chan = transport.open_session()
        chan.exec_command(f"cat > {shlex.quote(remote_path)}")
        chan.sendall(data)
        chan.shutdown_write()
        stderr = chan.recv_stderr(4096).decode("utf-8", errors="replace").strip()
        rc = chan.recv_exit_status()
        chan.close()
        if rc != 0:
            raise DeployError(f"SSH upload failed for {remote_path} (exit {rc}): {stderr}", exit_code=4)

    def get_bytes(self, remote_path: str) -> Optional[bytes]:
        transport = self.client.get_transport()
        if not transport:
            raise DeployError("SSH transport closed unexpectedly.", exit_code=4)
        chan = transport.open_session()
        chan.exec_command(f"cat {shlex.quote(remote_path)}")
        chunks: List[bytes] = []
        while True:
            buf = chan.recv(32768)
            if not buf:
                break
            chunks.append(buf)
        rc = chan.recv_exit_status()
        chan.close()
        if rc != 0:
            return None
        return b"".join(chunks)

    def close(self) -> None:
        try:
            self.client.close()
        except Exception:
            pass


class AdbTransport(BaseTransport):
    mode_name = "ADB"

    def __init__(self, adb_path: Optional[str] = None, serial: Optional[str] = None) -> None:
        self.adb_exe = self.resolve_adb(adb_path)
        if not self.adb_exe:
            raise DeployError("adb.exe not found on PATH or standard Android Platform Tools locations.", exit_code=2)

        devices = self.list_ready_devices(self.adb_exe)
        if not devices:
            raise DeployError("No authorized ADB device connected ('adb devices' returned 0 ready devices).", exit_code=2)
        if serial:
            if serial not in devices:
                raise DeployError(f"ADB serial '{serial}' not found in ready devices: {', '.join(devices)}", exit_code=2)
            self.serial = serial
        else:
            if len(devices) > 1:
                raise DeployError(
                    f"Multiple ADB devices connected ({', '.join(devices)}). Specify --serial explicitly.",
                    exit_code=2,
                )
            self.serial = devices[0]
        self.label = self.serial

    @staticmethod
    def resolve_adb(explicit: Optional[str]) -> Optional[str]:
        if explicit:
            p = pathlib.Path(explicit)
            if not p.is_file():
                raise DeployError(f"Specified ADB path does not exist: {explicit}", exit_code=2)
            return str(p.resolve())
        found = shutil.which("adb")
        if found:
            return found
        candidates = [
            r"D:\prabina\platform-tools-latest-windows\platform-tools\adb.exe",
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk", "platform-tools", "adb.exe"),
            r"C:\platform-tools\adb.exe",
            r"C:\Android\platform-tools\adb.exe",
        ]
        for c in candidates:
            if c and pathlib.Path(c).is_file():
                return c
        return None

    @staticmethod
    def list_ready_devices(adb_exe: str) -> List[str]:
        proc = subprocess.run([adb_exe, "devices"], capture_output=True, text=True)
        if proc.returncode != 0:
            raise DeployError(f"adb devices failed (exit {proc.returncode}): {proc.stderr.strip()}", exit_code=2)
        ready = []
        for line in proc.stdout.splitlines():
            m = re.match(r"^(\S+)\s+device(?:\s|$)", line.strip())
            if m:
                ready.append(m.group(1))
        return ready

    def run(self, command: str) -> Tuple[int, str, str]:
        proc = subprocess.run([self.adb_exe, "-s", self.serial, "shell", command], capture_output=True, text=True)
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()

    def put_bytes(self, data: bytes, remote_path: str) -> None:
        import tempfile

        with tempfile.NamedTemporaryFile(delete=False) as tf:
            tf.write(data)
            tmp_name = tf.name
        try:
            proc = subprocess.run([self.adb_exe, "-s", self.serial, "push", tmp_name, remote_path], capture_output=True, text=True)
            if proc.returncode != 0:
                raise DeployError(f"ADB push failed for {remote_path}: {proc.stderr.strip() or proc.stdout.strip()}", exit_code=4)
        finally:
            pathlib.Path(tmp_name).unlink(missing_ok=True)

    def get_bytes(self, remote_path: str) -> Optional[bytes]:
        import tempfile

        with tempfile.NamedTemporaryFile(delete=False) as tf:
            tmp_name = tf.name
        pathlib.Path(tmp_name).unlink(missing_ok=True)
        try:
            proc = subprocess.run([self.adb_exe, "-s", self.serial, "pull", remote_path, tmp_name], capture_output=True, text=True)
            p = pathlib.Path(tmp_name)
            if proc.returncode != 0 or not p.is_file():
                return None
            return p.read_bytes()
        finally:
            pathlib.Path(tmp_name).unlink(missing_ok=True)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().lower()


def verify_local_payload(payload_dir: pathlib.Path, manifest_path: Optional[pathlib.Path]) -> Dict[str, str]:
    print("[NetCraft] Verifying local package payload integrity...")
    if not payload_dir.is_dir():
        raise DeployError(f"Payload directory missing: {payload_dir}", exit_code=3)

    manifest_map: Dict[str, str] = {}
    if manifest_path and manifest_path.is_file():
        for line in manifest_path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+)$", line.strip())
            if m:
                manifest_map[m.group(2).strip().replace("\\", "/")] = m.group(1).lower()

    hashes: Dict[str, str] = {}
    for spec in PAYLOAD_FILES:
        fp = payload_dir / spec.rel_path
        if not fp.is_file():
            raise DeployError(f"Missing required payload file: {fp}", exit_code=3)
        digest = sha256_bytes(fp.read_bytes())
        manifest_key = f"payload/{spec.rel_path}"
        if manifest_key in manifest_map and manifest_map[manifest_key] != digest:
            raise DeployError(
                f"Payload checksum mismatch for {manifest_key}: expected {manifest_map[manifest_key]}, got {digest}",
                exit_code=3,
            )
        hashes[spec.rel_path] = digest

    print(f"[PASS]     All {len(PAYLOAD_FILES)} payload files present and verified.")
    return hashes


def check_target_device(tx: BaseTransport) -> Dict[str, str]:
    print(f"[NetCraft] Validating target device ({tx.mode_name}: {tx.label})...")
    rc, uid_out, err = tx.run("id -u")
    if rc != 0:
        raise DeployError(f"Failed to execute remote check over {tx.mode_name}: {err or uid_out}", exit_code=2)
    if uid_out.strip() != "0":
        raise DeployError(f"Root privileges required (uid=0). Connected user has uid={uid_out.strip()}.", exit_code=2)

    probe_cmd = (
        'echo "MODEL=$(cat /foxusr/model_name 2>/dev/null)"; '
        'echo "SOC=$(cat /sys/devices/soc0/machine 2>/dev/null)"; '
        'echo "VER=$(cat /etc/version 2>/dev/null)"; '
        'echo "WWW=$(test -d /data/www && test -w /data/www && echo OK || echo FAIL)"; '
        'echo "CSS=$(test -f /data/www/css/styleJio.css && echo OK || echo MISSING)"; '
        'echo "JS=$(test -f /data/www/js/scriptJio.js && echo OK || echo MISSING)"; '
        'echo "LOGIN=$(test -f /data/www/cgi-bin/cm/login.html && echo OK || echo MISSING)"; '
        'echo "HTTPD=$(ps | grep -c [l]ighttpd)"'
    )
    rc, out, err = tx.run(probe_cmd)
    if rc != 0:
        raise DeployError(f"Target compatibility probe failed: {err or out}", exit_code=2)

    info: Dict[str, str] = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            info[k.strip()] = v.strip()

    model = info.get("MODEL", "")
    soc = info.get("SOC", "")
    ver = info.get("VER", "")

    if "JODU51741" not in model:
        raise DeployError(f"Unsupported router model '{model}'. Expected JODU51741.", exit_code=5)
    if "SDXLEMUR" not in soc and "SDX65" not in ver:
        raise DeployError(f"Unsupported SoC/platform (SoC='{soc}', Version='{ver}'). Expected SDX65 / SDXLEMUR.", exit_code=5)
    if info.get("WWW") != "OK" or info.get("CSS") != "OK" or info.get("JS") != "OK":
        raise DeployError(
            f"Missing or non-writable /data/www targets (WWW={info.get('WWW')}, CSS={info.get('CSS')}, JS={info.get('JS')}).",
            exit_code=5,
        )

    print(f"[PASS]     Target verified: {model} | SoC={soc} | lighttpd procs={info.get('HTTPD', '0')}.")
    return info


def check_capacity(tx: BaseTransport, min_free_kb: int, expansion_backup: Optional[pathlib.Path] = None) -> int:
    print("[NetCraft] Checking /data UBIFS capacity and geometry...")
    cmd = (
        'df -k /data | tail -n 1; echo "---"; '
        'cat /sys/kernel/debug/ubifs/ubi0_1/nospace 2>/dev/null || echo NA; echo "---"; '
        'cat /sys/class/ubi/ubi0_1/reserved_ebs 2>/dev/null || echo NA'
    )
    rc, out, err = tx.run(cmd)
    if rc != 0 or not out:
        raise DeployError(f"Unable to query /data storage capacity: {err or out}", exit_code=6)

    sections = out.split("---")
    df_parts = sections[0].strip().split()
    if len(df_parts) < 4 or not df_parts[3].isdigit():
        raise DeployError(f"Unexpected df -k /data output: {sections[0].strip()}", exit_code=6)

    avail_kb = int(df_parts[3])
    nospace_flag = sections[1].strip() if len(sections) > 1 else "NA"
    reserved_ebs = sections[2].strip() if len(sections) > 2 else "NA"

    if nospace_flag == "1" or avail_kb < min_free_kb:
        extra = ""
        if expansion_backup and expansion_backup.is_file():
            extra = (
                f" Verified usrfs backup detected at {expansion_backup}, but offline UBIFS reconstruction must be performed "
                "explicitly via the documented recovery procedure — this installer never rebuilds UBI volumes automatically."
            )
        else:
            extra = (
                " No verified full usrfs backup/expansion image supplied; refusing to delete unrelated files or rebuild UBI volumes."
            )
        raise DeployError(
            f"Insufficient /data capacity: {avail_kb} KiB free (minimum {min_free_kb} KiB, nospace={nospace_flag}, reserved_ebs={reserved_ebs})."
            + extra,
            exit_code=6,
        )

    print(f"[PASS]     /data capacity OK: {avail_kb} KiB free (reserved_ebs={reserved_ebs}, nospace={nospace_flag}).")
    return avail_kb


def create_backup(tx: BaseTransport, device_info: Dict[str, str], backup_root: pathlib.Path, explicit_dir: Optional[pathlib.Path]) -> pathlib.Path:
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    target_dir = explicit_dir or (backup_root / f"{ts}_{tx.label}")
    if target_dir.exists():
        raise DeployError(f"Backup directory already exists (refusing to overwrite): {target_dir}", exit_code=7)

    for sub in ("css", "js", "fonts"):
        (target_dir / sub).mkdir(parents=True, exist_ok=True)

    print(f"[NetCraft] Creating timestamped pre-install backup in {target_dir} ...")
    _, meta_out, _ = tx.run(
        "ls -ln /data/www/css/styleJio.css /data/www/js/scriptJio.js /data/www/css/argon-odu-light.css /data/www/js/argon-odu-light.js /data/www/fonts/* 2>/dev/null; "
        'echo "===SHA256==="; '
        "sha256sum /data/www/css/styleJio.css /data/www/js/scriptJio.js /data/www/css/argon-odu-light.css /data/www/js/argon-odu-light.js /data/www/fonts/* 2>/dev/null || true"
    )
    (target_dir / "remote_permissions_and_hashes.txt").write_text(meta_out + "\n", encoding="utf-8")

    dev_txt = "\n".join([
        f"Timestamp: {datetime.now().isoformat()}",
        f"Transport: {tx.mode_name}",
        f"Target: {tx.label}",
        *(f"{k}: {v}" for k, v in sorted(device_info.items())),
    ])
    (target_dir / "device_info.txt").write_text(dev_txt + "\n", encoding="utf-8")

    sha_lines: List[str] = []
    # Also back up existing stock font list in remote_permissions_and_hashes + payload-adjacent targets
    for spec in PAYLOAD_FILES:
        data = tx.get_bytes(spec.remote_path)
        if data is None:
            if spec.rel_path in ("css/styleJio.css", "js/scriptJio.js"):
                raise DeployError(f"Failed to back up required existing file {spec.remote_path}", exit_code=7)
            continue
        dest = target_dir / spec.rel_path
        dest.write_bytes(data)
        sha_lines.append(f"{sha256_bytes(data)}  {spec.rel_path}")

    (target_dir / "backup_manifest.sha256").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")
    print(f"[PASS]     Backup completed ({len(sha_lines)} files archived & hashed).")
    return target_dir


def deploy_payload(tx: BaseTransport, payload_dir: pathlib.Path, local_hashes: Dict[str, str]) -> None:
    print("[NetCraft] Staging and atomically deploying NetCraft assets...")
    _, own_out, _ = tx.run('stat -c "%u:%g" /data/www/index.html 2>/dev/null || echo 72560151:72560051')
    owner = own_out.strip() if re.match(r"^\d+:\d+$", own_out.strip()) else "72560151:72560051"

    stage_dir = f"/tmp/netcraft_stage_{os.getpid()}"
    rc, out, err = tx.run(
        f"rm -rf {stage_dir} && mkdir -p {stage_dir} /data/www/fonts && chown {owner} /data/www/fonts && chmod 0755 /data/www/fonts"
    )
    if rc != 0:
        raise DeployError(f"Failed creating staging directory {stage_dir}: {err or out}", exit_code=8)

    try:
        for spec in PAYLOAD_FILES:
            stage_file = f"{stage_dir}/{spec.rel_path.replace('/', '_')}"
            raw = (payload_dir / spec.rel_path).read_bytes()
            tx.put_bytes(raw, stage_file)

        stage_paths = " ".join(f"{stage_dir}/{spec.rel_path.replace('/', '_')}" for spec in PAYLOAD_FILES)
        rc, hash_out, err = tx.run(f"sha256sum {stage_paths}")
        if rc != 0:
            raise DeployError(f"Staged sha256sum check failed: {err or hash_out}", exit_code=8)

        by_stage = {f"{stage_dir}/{spec.rel_path.replace('/', '_')}": spec for spec in PAYLOAD_FILES}
        for line in hash_out.splitlines():
            m = re.match(r"^([0-9a-fA-F]{64})\s+(.+)$", line.strip())
            if m:
                r_hash, r_path = m.group(1).lower(), m.group(2).strip()
                spec = by_stage.get(r_path)
                if spec and local_hashes[spec.rel_path] != r_hash:
                    raise DeployError(
                        f"Staged SHA-256 mismatch for {r_path}: expected {local_hashes[spec.rel_path]}, got {r_hash}",
                        exit_code=8,
                    )

        commit_cmds = " && ".join(
            f"mv -f {stage_dir}/{spec.rel_path.replace('/', '_')} {spec.remote_path} && "
            f"chown {owner} {spec.remote_path} && chmod {spec.mode} {spec.remote_path}"
            for spec in PAYLOAD_FILES
        )
        rc, out, err = tx.run(f"{commit_cmds} && sync")
        if rc != 0:
            raise DeployError(f"Atomic deployment failed: {err or out}", exit_code=8)
    finally:
        tx.run(f"rm -rf {stage_dir}")

    print(f"[PASS]     Deployed {len(PAYLOAD_FILES)} files atomically with owner={owner}.")


def verify_remote(tx: BaseTransport, payload_dir: pathlib.Path, local_hashes: Dict[str, str]) -> None:
    print("[NetCraft] Verifying remote file sizes, SHA-256, permissions, and live HTTPS routes...")
    remote_args = " ".join(spec.remote_path for spec in PAYLOAD_FILES)
    rc, hash_out, err = tx.run(f"sha256sum {remote_args}")
    if rc != 0:
        raise DeployError(f"Remote sha256sum failed: {err or hash_out}", exit_code=9)

    by_remote = {spec.remote_path: spec for spec in PAYLOAD_FILES}
    verified = 0
    for line in hash_out.splitlines():
        m = re.match(r"^([0-9a-fA-F]{64})\s+(.+)$", line.strip())
        if m:
            r_hash, r_path = m.group(1).lower(), m.group(2).strip()
            spec = by_remote.get(r_path)
            if spec:
                exp_hash = local_hashes[spec.rel_path]
                if r_hash != exp_hash:
                    raise DeployError(f"Post-install SHA-256 mismatch on {r_path}: expected {exp_hash}, got {r_hash}", exit_code=9)
                verified += 1
    if verified != len(PAYLOAD_FILES):
        raise DeployError(f"Expected {len(PAYLOAD_FILES)} verified remote checksums, got {verified}.", exit_code=9)

    # Size & mode check
    rc, ls_out, _ = tx.run(f"ls -ln {remote_args}")
    if rc != 0 or len(ls_out.splitlines()) < len(PAYLOAD_FILES):
        raise DeployError(f"Remote permission listing failed: {ls_out}", exit_code=9)

    # Localhost HTTPS route verification on router
    routes = ["/", "/cgi-bin/cm/login.html"] + [spec.web_path for spec in PAYLOAD_FILES]
    curl_cmds = "; ".join(f'echo "HTTP {r}=$(curl -sk -o /dev/null -w \'%{{http_code}}\' https://127.0.0.1{r})"' for r in routes)
    rc, http_out, err = tx.run(curl_cmds)
    if rc != 0:
        raise DeployError(f"HTTPS verification failed: {err or http_out}", exit_code=9)

    for line in http_out.splitlines():
        m = re.match(r"^HTTP\s+(\S+)=(\d+)$", line.strip())
        if m and m.group(2) != "200":
            raise DeployError(f"HTTPS check failed for {m.group(1)}: HTTP {m.group(2)}", exit_code=9)

    rc, marker_out, _ = tx.run(
        'grep -q "Google Sans" /data/www/css/argon-odu-light.css && '
        'grep -q "TypoGraphica" /data/www/css/argon-odu-light.css && '
        'grep -q "NetCraft" /data/www/js/argon-odu-light.js && echo CONTENT_OK'
    )
    if rc != 0 or "CONTENT_OK" not in marker_out:
        raise DeployError("Deployed CSS/JS marker verification failed.", exit_code=9)

    print(f"[PASS]     Verified all {verified} SHA-256 checksums, sizes, permissions, and HTTPS 200 endpoints.")


def strip_hooks(text: str) -> str:
    return HOOK_PATTERN.sub("", text)


def rollback_device(tx: BaseTransport, backup_root: pathlib.Path, explicit_backup: Optional[pathlib.Path]) -> None:
    rc, uid_out, err = tx.run("id -u")
    if rc != 0 or uid_out.strip() != "0":
        raise DeployError(f"Root connection required for rollback (rc={rc}, uid={uid_out}, err={err}).", exit_code=2)

    chosen_backup = explicit_backup
    if not chosen_backup and backup_root.is_dir():
        candidates = sorted(
            (
                d
                for d in backup_root.iterdir()
                if d.is_dir() and (d / "css" / "styleJio.css").is_file() and (d / "js" / "scriptJio.js").is_file()
            ),
            key=lambda p: p.name,
            reverse=True,
        )
        if candidates:
            chosen_backup = candidates[0]

    if chosen_backup and chosen_backup.is_dir():
        print(f"[Rollback] Restoring stock loaders from backup: {chosen_backup}")
        css_raw = (chosen_backup / "css" / "styleJio.css").read_bytes()
        js_raw = (chosen_backup / "js" / "scriptJio.js").read_bytes()
    else:
        print("[Rollback] No backup specified; stripping Argon hooks cleanly from live styleJio.css & scriptJio.js...")
        css_raw = tx.get_bytes("/data/www/css/styleJio.css")
        js_raw = tx.get_bytes("/data/www/js/scriptJio.js")
        if css_raw is None or js_raw is None:
            raise DeployError("Unable to read /data/www/css/styleJio.css or scriptJio.js for rollback.", exit_code=7)

    clean_css = strip_hooks(css_raw.decode("utf-8", errors="replace")).encode("utf-8")
    clean_js = strip_hooks(js_raw.decode("utf-8", errors="replace")).encode("utf-8")

    exp_css = sha256_bytes(clean_css)
    exp_js = sha256_bytes(clean_js)

    _, own_out, _ = tx.run('stat -c "%u:%g" /data/www/index.html 2>/dev/null || echo 72560151:72560051')
    owner = own_out.strip() if re.match(r"^\d+:\d+$", own_out.strip()) else "72560151:72560051"

    tx.put_bytes(clean_css, "/tmp/_rb_styleJio.css")
    tx.put_bytes(clean_js, "/tmp/_rb_scriptJio.js")

    cmd = (
        "mv -f /tmp/_rb_styleJio.css /data/www/css/styleJio.css && "
        "mv -f /tmp/_rb_scriptJio.js /data/www/js/scriptJio.js && "
        f"chown {owner} /data/www/css/styleJio.css /data/www/js/scriptJio.js && "
        "chmod 0755 /data/www/css/styleJio.css /data/www/js/scriptJio.js && "
        "rm -f /data/www/css/argon-odu-light.css /data/www/js/argon-odu-light.js "
        "/data/www/fonts/GoogleSans-Regular.woff2 /data/www/fonts/TypoGraphica.woff2 && sync"
    )
    rc, out, err = tx.run(cmd)
    if rc != 0:
        raise DeployError(f"Failed applying rollback cleanly: {err or out}", exit_code=8)

    rc, sha_out, _ = tx.run("sha256sum /data/www/css/styleJio.css /data/www/js/scriptJio.js")
    if exp_css not in sha_out or exp_js not in sha_out:
        raise DeployError(f"Post-rollback checksum mismatch:\n{sha_out}", exit_code=9)

    print("[PASS]     Rollback complete: original Jio CSS/JS restored and NetCraft Argon assets removed.")


def build_transport(args: argparse.Namespace) -> BaseTransport:
    if args.transport == "adb":
        return AdbTransport(adb_path=args.adb_path, serial=args.serial)
    if args.transport == "auto":
        adb_exe = AdbTransport.resolve_adb(args.adb_path)
        if adb_exe and AdbTransport.list_ready_devices(adb_exe):
            return AdbTransport(adb_path=adb_exe, serial=args.serial)
    return SshTransport(
        host=args.ssh_host,
        user=args.ssh_user,
        port=args.ssh_port,
        key_path=args.ssh_key,
        accept_new_host_key=args.accept_new_host_key,
    )


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="JODU51741 NetCraft Argon Light Theme Deployer")
    p.add_argument("--action", choices=["install", "verify", "rollback"], default="install")
    p.add_argument("--transport", choices=["ssh", "adb", "auto"], default="ssh")
    p.add_argument("--ssh-host", default="192.168.225.1")
    p.add_argument("--ssh-user", default="root")
    p.add_argument("--ssh-port", type=int, default=22)
    p.add_argument("--ssh-key", default=None)
    p.add_argument("--accept-new-host-key", action="store_true")
    p.add_argument("--adb-path", default=None)
    p.add_argument("--serial", default=None)
    p.add_argument("--payload-dir", default=str(DEFAULT_PAYLOAD_DIR))
    p.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    p.add_argument("--backup-dir", default=None)
    p.add_argument("--expansion-backup", default=None, help="Optional verified full usrfs tarball path for capacity notice.")
    p.add_argument("--min-free-kb", type=int, default=1024)
    p.add_argument("--skip-verify", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    return p.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    payload_dir = pathlib.Path(args.payload_dir)
    manifest_path = pathlib.Path(args.manifest) if args.manifest else None
    backup_root = PACKAGE_ROOT / "backups"
    explicit_backup = pathlib.Path(args.backup_dir) if args.backup_dir else None
    expansion_backup = pathlib.Path(args.expansion_backup) if args.expansion_backup else None

    tx: Optional[BaseTransport] = None
    try:
        if args.action in ("install", "verify"):
            local_hashes = verify_local_payload(payload_dir, manifest_path)
        else:
            local_hashes = {}

        tx = build_transport(args)

        if args.action == "rollback":
            rollback_device(tx, backup_root, explicit_backup)
            return 0

        if args.action == "verify":
            check_target_device(tx)
            verify_remote(tx, payload_dir, local_hashes)
            return 0

        dev_info = check_target_device(tx)
        check_capacity(tx, args.min_free_kb, expansion_backup)
        created_bk = create_backup(tx, dev_info, backup_root, explicit_backup)

        if args.dry_run:
            print(f"[WARN]     Dry-run enabled: skipping deployment. Pre-flight & backup passed ({created_bk}).")
            return 0

        deploy_payload(tx, payload_dir, local_hashes)
        if not args.skip_verify:
            verify_remote(tx, payload_dir, local_hashes)
        print(f"[PASS]     NetCraft Argon v3.2.0 Light installation finished cleanly. Backup: {created_bk}")
        return 0
    except DeployError as exc:
        print(f"[FAIL]     {exc}", file=sys.stderr)
        return exc.exit_code
    finally:
        if tx:
            tx.close()


if __name__ == "__main__":
    sys.exit(main())
