# JODU51741 NetCraft — Compatibility & Safety Constraints Report

## 1. Supported Hardware & Firmware Envelope

`install.ps1` enforces strict runtime verification before modifying any file on a target router:

1. **Privilege Check:** Remote `id -u` must equal `0` (`uid=0(root)`).
2. **Model Check:** `/foxusr/model_name` must match `JODU51741` (tested against `JODU51741 (Sub6)`).
3. **SoC / Platform Check:** `/sys/devices/soc0/machine` must match `SDXLEMUR*` or `/etc/version` must match `SDX65`.
4. **Web Tree Check:** `/data/www`, `/data/www/css/styleJio.css`, and `/data/www/js/scriptJio.js` must exist.
5. **Storage Headroom Check:** `df -k /data` must report at least `-MinFreeKb` (`1024` KiB default) free before staging starts.

## 2. UBIFS Storage Geometry Consideration on Stock JODU51741 Units

Certain JODU51741 units ship with `ubi0_1` (`/data`, `usrfs`) allocated `96` LEBs (~`23.2 MiB`), while the pre-flashed UBIFS image superblock has `max_leb_cnt` sized for ~`21` LEBs (~`5.2 MiB`), causing `/data` to hit `nospace=1` (`0 bytes` free) even though `~18 MiB` of the UBI volume is unused.

- If a target JODU51741 reports `0 KiB` free or `nospace=1`, `install.ps1` **aborts cleanly prior to any write** with exit code `6`.
- Operators recover full capacity using an offline `mkfs.ubifs` reconstruction in WSL/Linux matching `/sys/class/ubi/ubi0_1/reserved_ebs` (`-m 4096 -e 253952 -c 96 -x lzo`), detailed step-by-step in `JODU51741_NetCraft_Interface.md`.

## 3. Transport & Credential Security

- **ADB Transport:** Uses Windows `adb.exe`; rejects ambiguous multi-device connections unless `-Serial` is passed explicitly.
- **SSH Transport:** Uses native Windows OpenSSH (`ssh.exe` / legacy SCP `-O` protocol on `scp.exe` for BusyBox/Dropbear compatibility without SFTP server).
- **Zero Embedded Credentials:** No passwords, PINs, or private keys are stored in scripts or documentation. OpenSSH prompts interactively or uses `-SshKeyPath`.
