# JODU51741 NetCraft Argon Light Interface

A non-destructive, presentation-only **Light Mode** Web UI theme and installer for the **JODU51741** Outdoor Unit (Qualcomm Snapdragon X65 / `SDXLEMUR-SD`), adapted from official OpenWrt **Argon `v3.2.0`** ([`jerrykuku/luci-theme-argon`](https://github.com/jerrykuku/luci-theme-argon)) with **NetCraft** visual branding and offline-bundled WOFF2 typography.

---

## Quick Install via ODU SSH Shell (Easiest — Copy & Paste)

Connect to your JODU51741 over SSH (`ssh root@192.168.225.1`) and paste the **complete `sh` installer script** below directly into the router's shell.

It automatically checks hardware compatibility (`JODU51741` / `SDX65`), verifies `/data` free space, backs up clean stock CSS/JS originals to `/data/.netcraft-backup/`, downloads only the 4 verified Argon `v3.2.0` files, checks exact **SHA-256 checksums**, installs permanently into `/data/www/`, and verifies HTTPS `200` on `127.0.0.1:443`.

> **Requires internet access on the ODU.** If your ODU has no SIM/internet connectivity yet, use the [Offline Windows PC Installer](#alternative-offline-pc-installer-powershell--python) below.

### Copy-Paste Install Script (Run inside ODU SSH shell)

```sh
tr -d '\r' <<'NETCRAFT_INSTALL_EOF' > /tmp/nc_install.sh
#!/bin/sh
set -eu

MODEL_FILE="${NETCRAFT_MODEL_FILE:-/foxusr/model_name}"
SOC_FILE="${NETCRAFT_SOC_FILE:-/sys/devices/soc0/machine}"
VER_FILE="${NETCRAFT_VER_FILE:-/etc/version}"
NOSPACE_FILE="${NETCRAFT_NOSPACE_FILE:-/sys/kernel/debug/ubifs/ubi0_1/nospace}"
DATA_MOUNT="${NETCRAFT_DATA_MOUNT:-/data}"
WWW_DIR="${NETCRAFT_WWW_DIR:-/data/www}"
BACKUP_DIR="${NETCRAFT_BACKUP_DIR:-/data/.netcraft-backup}"
TMP_DIR="/tmp/netcraft_sh_$$"

H_CSS="415f58803356752e2e8b7f26256a673f384025f32287d844c29ad818c2f72577"
H_JS="c636bf0f7be1624648a86dffbb7da4cefde9225e281d85645434bcc0490c8693"
H_FONT_SAN="9f6445c6bd91325575450f32dd35f9af8e380269bf4d0fbf79a645ab3e24bfbd"
H_FONT_BRAND="b6d740a1f662d38df0300a8cfc337bca60a00bfe2c95f28ed81ceccae98d17f6"

cleanup() {
    rm -rf "$TMP_DIR"
}
trap cleanup EXIT INT TERM

echo "[NetCraft] Checking environment..."
if [ "$(id -u)" -ne 0 ]; then
    echo "[FAIL] Run this script as root (uid=0)." >&2
    exit 1
fi

MODEL="$(cat "$MODEL_FILE" 2>/dev/null || true)"
SOC="$(cat "$SOC_FILE" 2>/dev/null || true)"
VER="$(cat "$VER_FILE" 2>/dev/null || true)"

case "$MODEL" in
    *JODU51741*) ;;
    *) echo "[FAIL] Unsupported model: '$MODEL' (expected JODU51741)." >&2; exit 2 ;;
esac

case "$SOC $VER" in
    *SDXLEMUR*|*SDX65*) ;;
    *) echo "[FAIL] Unsupported platform (SoC='$SOC', Ver='$VER'). Expected SDX65." >&2; exit 2 ;;
esac

if [ ! -d "$WWW_DIR" ] || [ ! -w "$WWW_DIR" ] || [ ! -f "$WWW_DIR/css/styleJio.css" ] || [ ! -f "$WWW_DIR/js/scriptJio.js" ]; then
    echo "[FAIL] Missing or non-writable $WWW_DIR Web UI files." >&2
    exit 2
fi

NOSPACE="$(cat "$NOSPACE_FILE" 2>/dev/null || echo 0)"
RES_EBS="$(cat /sys/class/ubi/ubi0_1/reserved_ebs 2>/dev/null || echo NA)"
DF_LINE="$(df -k "$DATA_MOUNT" | tail -n 1)"
TOTAL_KB="$(printf '%s\n' "$DF_LINE" | awk '{print $2}')"
AVAIL_KB="$(printf '%s\n' "$DF_LINE" | awk '{print $4}')"
if [ "$NOSPACE" = "1" ] || [ -z "$AVAIL_KB" ] || [ "$AVAIL_KB" -lt 1024 ]; then
    echo "[FAIL] Insufficient free space on $DATA_MOUNT (${AVAIL_KB:-0} KiB free of ${TOTAL_KB:-?} KiB, reserved_ebs=$RES_EBS, nospace=$NOSPACE)." >&2
    echo "       Stock JODU51741 firmware caps usrfs at 21 LEBs inside a 96-LEB volume." >&2
    echo "       Do NOT delete system files. Expand /data cleanly first per README.md / JODU51741_NetCraft_Interface.md." >&2
    exit 3
fi
echo "[PASS] Device OK: $MODEL | $SOC | $DATA_MOUNT free=${AVAIL_KB} KiB"

fetch() {
    url="$1"
    dest="$2"
    curl -fsSL "$url" -o "$dest" 2>/dev/null || curl -kfsSL "$url" -o "$dest"
}

check_sha() {
    file="$1"
    expected="$2"
    got="$(sha256sum "$file" | awk '{print $1}')"
    if [ "$got" != "$expected" ]; then
        echo "[FAIL] SHA-256 mismatch for $file (got $got, expected $expected)" >&2
        exit 4
    fi
}

strip_markers() {
    awk '
        /\/\* JODU51741 ARGON LIGHT THEME - BEGIN \*\// { skip=1; next }
        /\/\* JODU51741 ARGON LIGHT THEME - END \*\// { skip=0; next }
        !skip { print }
    ' "$1"
}

BASE_URL="${NETCRAFT_BASE_URL:-https://raw.githubusercontent.com/dev-prabina/AF-Customisation/feat/odu-51741-netcraft-interface/ODU/51741/payload}"
MAIN_URL="https://raw.githubusercontent.com/dev-prabina/AF-Customisation/main/ODU/51741/payload"

mkdir -p "$TMP_DIR"
echo "[NetCraft] Downloading NetCraft Argon v3.2.0 assets..."
if ! fetch "$BASE_URL/css/argon-odu-light.css" "$TMP_DIR/argon-odu-light.css"; then
    echo "[INFO] Retrying from main branch..."
    BASE_URL="$MAIN_URL"
    fetch "$BASE_URL/css/argon-odu-light.css" "$TMP_DIR/argon-odu-light.css"
fi
fetch "$BASE_URL/js/argon-odu-light.js" "$TMP_DIR/argon-odu-light.js"
fetch "$BASE_URL/fonts/GoogleSans-Regular.woff2" "$TMP_DIR/GoogleSans-Regular.woff2"
fetch "$BASE_URL/fonts/TypoGraphica.woff2" "$TMP_DIR/TypoGraphica.woff2"

check_sha "$TMP_DIR/argon-odu-light.css" "$H_CSS"
check_sha "$TMP_DIR/argon-odu-light.js" "$H_JS"
check_sha "$TMP_DIR/GoogleSans-Regular.woff2" "$H_FONT_SAN"
check_sha "$TMP_DIR/TypoGraphica.woff2" "$H_FONT_BRAND"
echo "[PASS] Downloaded & SHA-256 verified all 4 NetCraft assets."

mkdir -p "$BACKUP_DIR"
if [ ! -f "$BACKUP_DIR/styleJio.css.orig" ]; then
    strip_markers "$WWW_DIR/css/styleJio.css" > "$BACKUP_DIR/styleJio.css.orig"
fi
if [ ! -f "$BACKUP_DIR/scriptJio.js.orig" ]; then
    strip_markers "$WWW_DIR/js/scriptJio.js" > "$BACKUP_DIR/scriptJio.js.orig"
fi
ls -ln "$WWW_DIR/css/styleJio.css" "$WWW_DIR/js/scriptJio.js" > "$BACKUP_DIR/permissions.txt"
sha256sum "$BACKUP_DIR/styleJio.css.orig" "$BACKUP_DIR/scriptJio.js.orig" > "$BACKUP_DIR/SHA256SUMS"
echo "[PASS] Clean original backup stored in $BACKUP_DIR"

cat <<'EOF' > "$TMP_DIR/styleJio.css"
/* JODU51741 ARGON LIGHT THEME - BEGIN */
@import url("/css/argon-odu-light.css?v=3.2.0-nc2");
/* JODU51741 ARGON LIGHT THEME - END */
EOF
strip_markers "$BACKUP_DIR/styleJio.css.orig" >> "$TMP_DIR/styleJio.css"

strip_markers "$BACKUP_DIR/scriptJio.js.orig" > "$TMP_DIR/scriptJio.js"
printf '\n' >> "$TMP_DIR/scriptJio.js"
cat <<'EOF' >> "$TMP_DIR/scriptJio.js"
/* JODU51741 ARGON LIGHT THEME - BEGIN */
(function (w, d) {
    "use strict";
    if (d.documentElement) {
        d.documentElement.classList.add("argon-light-theme");
        d.documentElement.style.colorScheme = "light";
    }
    if (d.head && !d.querySelector('link[href*="argon-odu-light.css"]')) {
        var l = d.createElement("link");
        l.rel = "stylesheet";
        l.href = "/css/argon-odu-light.css?v=3.2.0-nc2";
        l.setAttribute("data-argon-theme", "light");
        d.head.appendChild(l);
    }
    if (!w.JioArgonLightTheme && d.head && !d.querySelector('script[src*="argon-odu-light.js"]')) {
        var s = d.createElement("script");
        s.type = "text/javascript";
        s.src = "/js/argon-odu-light.js?v=3.2.0-nc2";
        s.async = false;
        d.head.appendChild(s);
    }
})(window, document);
/* JODU51741 ARGON LIGHT THEME - END */
EOF

OWNER="$(stat -c '%u:%g' "$WWW_DIR/index.html" 2>/dev/null || echo '72560151:72560051')"
mkdir -p "$WWW_DIR/fonts"
chown "$OWNER" "$WWW_DIR/fonts" && chmod 0755 "$WWW_DIR/fonts"

mv -f "$TMP_DIR/argon-odu-light.css" "$WWW_DIR/css/argon-odu-light.css"
mv -f "$TMP_DIR/styleJio.css" "$WWW_DIR/css/styleJio.css"
mv -f "$TMP_DIR/argon-odu-light.js" "$WWW_DIR/js/argon-odu-light.js"
mv -f "$TMP_DIR/scriptJio.js" "$WWW_DIR/js/scriptJio.js"
mv -f "$TMP_DIR/GoogleSans-Regular.woff2" "$WWW_DIR/fonts/GoogleSans-Regular.woff2"
mv -f "$TMP_DIR/TypoGraphica.woff2" "$WWW_DIR/fonts/TypoGraphica.woff2"

chown "$OWNER" \
    "$WWW_DIR/css/argon-odu-light.css" "$WWW_DIR/css/styleJio.css" \
    "$WWW_DIR/js/argon-odu-light.js" "$WWW_DIR/js/scriptJio.js" \
    "$WWW_DIR/fonts/GoogleSans-Regular.woff2" "$WWW_DIR/fonts/TypoGraphica.woff2"
chmod 0755 \
    "$WWW_DIR/css/argon-odu-light.css" "$WWW_DIR/css/styleJio.css" \
    "$WWW_DIR/js/argon-odu-light.js" "$WWW_DIR/js/scriptJio.js" \
    "$WWW_DIR/fonts/GoogleSans-Regular.woff2" "$WWW_DIR/fonts/TypoGraphica.woff2"
sync

check_sha "$WWW_DIR/css/argon-odu-light.css" "$H_CSS"
check_sha "$WWW_DIR/js/argon-odu-light.js" "$H_JS"
check_sha "$WWW_DIR/fonts/GoogleSans-Regular.woff2" "$H_FONT_SAN"
check_sha "$WWW_DIR/fonts/TypoGraphica.woff2" "$H_FONT_BRAND"

if [ "${NETCRAFT_SKIP_HTTP:-0}" != "1" ]; then
    for path in / /cgi-bin/cm/login.html /css/styleJio.css /css/argon-odu-light.css /js/scriptJio.js /js/argon-odu-light.js /fonts/GoogleSans-Regular.woff2 /fonts/TypoGraphica.woff2; do
        code="$(curl -sk -o /dev/null -w '%{http_code}' "https://127.0.0.1$path")"
        if [ "$code" != "200" ]; then
            echo "[FAIL] HTTPS check failed on $path (HTTP $code)" >&2
            exit 5
        fi
    done
    echo "[PASS] Verified live HTTPS 200 on all NetCraft routes & fonts."
fi

echo "[PASS] JODU51741 NetCraft Argon Light interface installed permanently on $WWW_DIR."
echo "       Hard-refresh your browser (Ctrl+Shift+R) at https://192.168.225.1"
NETCRAFT_INSTALL_EOF
sh /tmp/nc_install.sh && rm -f /tmp/nc_install.sh
```

Or one-line shortcut (requires active internet on the ODU):

```sh
curl -kfsSL https://raw.githubusercontent.com/dev-prabina/AF-Customisation/feat/odu-51741-netcraft-interface/ODU/51741/install.sh | sh
```

After installation completes, hard-refresh your browser once (`Ctrl + Shift + R` or `Cmd + Shift + R`) at `https://192.168.225.1`.

---

### Copy-Paste Rollback Script (Run inside ODU SSH shell)

To permanently remove the NetCraft Argon theme and restore the stock Jio ODU interface at any time, paste this complete `sh` rollback script into the ODU SSH shell:

```sh
tr -d '\r' <<'NETCRAFT_ROLLBACK_EOF' > /tmp/nc_rollback.sh
#!/bin/sh
set -eu

WWW_DIR="${NETCRAFT_WWW_DIR:-/data/www}"
BACKUP_DIR="${NETCRAFT_BACKUP_DIR:-/data/.netcraft-backup}"
TMP_DIR="/tmp/netcraft_rb_$$"

cleanup() {
    rm -rf "$TMP_DIR"
}
trap cleanup EXIT INT TERM

if [ "$(id -u)" -ne 0 ]; then
    echo "[FAIL] Run this script as root (uid=0)." >&2
    exit 1
fi

if [ ! -f "$WWW_DIR/css/styleJio.css" ] || [ ! -f "$WWW_DIR/js/scriptJio.js" ]; then
    echo "[FAIL] Missing $WWW_DIR CSS/JS files." >&2
    exit 2
fi

strip_markers() {
    awk '
        /\/\* JODU51741 ARGON LIGHT THEME - BEGIN \*\// { skip=1; next }
        /\/\* JODU51741 ARGON LIGHT THEME - END \*\// { skip=0; next }
        !skip { print }
    ' "$1"
}

mkdir -p "$TMP_DIR"
if [ -f "$BACKUP_DIR/styleJio.css.orig" ] && [ -f "$BACKUP_DIR/scriptJio.js.orig" ]; then
    echo "[Rollback] Restoring original CSS/JS from $BACKUP_DIR..."
    strip_markers "$BACKUP_DIR/styleJio.css.orig" > "$TMP_DIR/styleJio.css"
    strip_markers "$BACKUP_DIR/scriptJio.js.orig" > "$TMP_DIR/scriptJio.js"
else
    echo "[Rollback] Removing Argon loader markers directly from live CSS/JS..."
    strip_markers "$WWW_DIR/css/styleJio.css" > "$TMP_DIR/styleJio.css"
    strip_markers "$WWW_DIR/js/scriptJio.js" > "$TMP_DIR/scriptJio.js"
fi

OWNER="$(stat -c '%u:%g' "$WWW_DIR/index.html" 2>/dev/null || echo '72560151:72560051')"
mv -f "$TMP_DIR/styleJio.css" "$WWW_DIR/css/styleJio.css"
mv -f "$TMP_DIR/scriptJio.js" "$WWW_DIR/js/scriptJio.js"
chown "$OWNER" "$WWW_DIR/css/styleJio.css" "$WWW_DIR/js/scriptJio.js"
chmod 0755 "$WWW_DIR/css/styleJio.css" "$WWW_DIR/js/scriptJio.js"

rm -f \
    "$WWW_DIR/css/argon-odu-light.css" \
    "$WWW_DIR/js/argon-odu-light.js" \
    "$WWW_DIR/fonts/GoogleSans-Regular.woff2" \
    "$WWW_DIR/fonts/TypoGraphica.woff2"
sync

if [ "${NETCRAFT_SKIP_HTTP:-0}" != "1" ]; then
    code_login="$(curl -sk -o /dev/null -w '%{http_code}' https://127.0.0.1/cgi-bin/cm/login.html)"
    code_argon="$(curl -sk -o /dev/null -w '%{http_code}' https://127.0.0.1/css/argon-odu-light.css)"
    if [ "$code_login" != "200" ] || [ "$code_argon" != "404" ]; then
        echo "[FAIL] Unexpected HTTPS state after rollback (login=$code_login, argon=$code_argon)." >&2
        exit 5
    fi
fi

echo "[PASS] Rollback complete: stock Jio ODU Web UI restored."
echo "       Hard-refresh your browser (Ctrl+Shift+R)."
NETCRAFT_ROLLBACK_EOF
sh /tmp/nc_rollback.sh && rm -f /tmp/nc_rollback.sh
```

---

### Troubleshooting: `0 KiB free` on `/data` (Stock JODU51741 Firmware Limit)

If a freshly flashed/stock JODU51741 prints:

```text
[FAIL] Insufficient free space on /data (0 KiB free of 3496 KiB, reserved_ebs=96, nospace=0).
```

This happens because factory firmware builds the `usrfs` UBIFS superblock for **21 LEBs (~3.4 MiB usable)** even though UBI volume `/dev/ubi0_1` already reserves **96 LEBs (~23.2 MiB total / ~18.2 MiB usable)**. You cannot install theme files onto `/data/www` until `/data` has free space.

**Do not delete system files inside `/data`, and never flash another unit's `usrfs` image onto your router.** Instead, safely expand your own router's `/data` volume once using WSL Ubuntu / Linux (`mtd-utils`) + SSH:

1. **Confirm geometry on the ODU:**
   ```sh
   ssh root@192.168.225.1 "df -k /data; cat /sys/class/ubi/ubi0_1/reserved_ebs /sys/class/ubi/ubi0_1/usable_eb_size"
   ```
   *(Expected: `96` reserved EBS, `253952` usable EB size, `3496` KiB total / `0` KiB free.)*

2. **Back up THAT router's `/data` tree and build an expanded UBIFS image in WSL / Linux:**
   ```bash
   mkdir -p ~/jodu51741-usrfs && cd ~/jodu51741-usrfs
   ssh root@192.168.225.1 "tar -cf - -C /data ." > usrfs-backup.tar
   mkdir -p rootfs_data && sudo tar --numeric-owner -xpf usrfs-backup.tar -C rootfs_data
   sudo mkfs.ubifs -r rootfs_data -m 4096 -e 253952 -c 96 -x lzo -o usrfs-expanded.ubifs
   sha256sum usrfs-expanded.ubifs
   ```

3. **Upload to RAM `/tmp`, verify checksum, unmount cleanly, flash `/dev/ubi0_1`, and remount (~14 MiB free):**
   ```bash
   scp -O usrfs-expanded.ubifs root@192.168.225.1:/tmp/usrfs-expanded.ubifs
   ssh root@192.168.225.1 '
     set -e
     sha256sum /tmp/usrfs-expanded.ubifs
     systemctl stop jio_edc.service || true
     start-stop-daemon -K -n lighttpd || killall lighttpd || true
     sleep 1
     umount /data
     ubiupdatevol /dev/ubi0_1 /tmp/usrfs-expanded.ubifs
     rm -f /tmp/usrfs-expanded.ubifs
     systemctl start data.mount || mount -t ubifs ubi0:usrfs /data
     systemctl start jio_edc.service || true
     lighttpd -f /data/lighttpd.conf || true
     df -h /data
   '
   ```
   *(Only proceed with `ubiupdatevol` if `umount /data` succeeds cleanly. Keep `usrfs-backup.tar` safely on your PC.)*

4. Once `df -h /data` reports `~14M` free, run the copy-paste installer (`install.sh`) or `.\install.ps1` cleanly.

---

## Main Features

- **Official OpenWrt Argon `v3.2.0` Light Design:** Clean `#f4f5f7` canvas, elevated `#ffffff` cards, `#5e72e4` Indigo header & active navigation accents, crisp `#dee2e6` borders, and semantic status badges.
- **Official Argon Typography & Local Fonts:** Uses Argon `v3.2.0`'s native `--font-family-sans-serif` stack (`Google Sans`) and `TypoGraphica` wordmark font, bundled offline under `/data/www/fonts/` (`16px` body/nav/inputs, `15px` submenus/table cells, `19px` card titles, `23px` page titles).
- **NetCraft Visual Branding:** Replaces visible `"JioODU"` branding and marigold logos with clean **NetCraft** typography and an Indigo SVG emblem.
- **Original Hardware & Backend Preserved:** Retains **`JODU51741`** hardware model identification, dynamic device hostnames, and 100% of original HTML templates, CGI binaries (`FXcgiMain`), cellular/eSIM/SIM settings, firewall rules, and administration features untouched.
- **Responsive Desktop & Mobile Views:** Tested at `1440x900` (desktop fixed `252px` sidebar rail) and `390x844` (mobile top bar, off-canvas drawer, collapsible cards) with zero horizontal overflow.
- **100% Offline Runtime on ODU:** Zero external CDN or Google Fonts requests during daily router UI use.

---

## Screenshots

### Before vs After — Desktop & Mobile Login

| Original Stock Jio ODU (Desktop) | NetCraft Argon v3.2.0 Light (Desktop) |
|---|---|
| ![Original Stock Login Desktop](screenshots/before/login_desktop_original.png) | ![NetCraft Argon Login Desktop](screenshots/after/login_desktop.png) |

| Original Stock Jio ODU (Mobile) | NetCraft Argon v3.2.0 Light (Mobile) |
|---|---|
| ![Original Stock Login Mobile](screenshots/before/login_mobile_original.png) | ![NetCraft Argon Login Mobile](screenshots/mobile/login_mobile.png) |

### Desktop Dashboard & Settings

| Network Status | Local Area Network (LAN) Status |
|---|---|
| ![Network Status](screenshots/after/network_status_desktop.png) | ![LAN Status](screenshots/after/lan_status_desktop.png) |

| Cellular Settings | Administration — User Management |
|---|---|
| ![Cellular Settings](screenshots/after/cellular_settings_desktop.png) | ![User Management](screenshots/after/admin_user_desktop.png) |

| ODU Device Status |
|---|
| ![ODU Device Status](screenshots/after/odu_device_desktop.png) |

### Mobile Views

| Mobile Network Status | Mobile Navigation Drawer |
|---|---|
| ![Mobile Network Status](screenshots/mobile/network_status_mobile.png) | ![Mobile Sidebar Drawer](screenshots/mobile/mobile_sidebar_open.png) |

> **Note:** Pre-theme captures in `screenshots/before/` document the live unmodified login screens; all device-sensitive identifiers (IMEI, IMSI, ICCID, passwords, public IPs) are absent or unpopulated in published captures.

---

## Compatibility

- **Supported Model:** `JODU51741 — Qualcomm SDX65` (`SDXLEMUR-SD`, firmware `LE.UM.6.2.6.r1-07700-SDX65.0-1`)
- **Web Server / Root:** `lighttpd` (HTTPS port `443`), document root `/data/www` (`ubi0:usrfs`)

> **Important:** Both `install.sh` and `install.ps1` verify `JODU51741` and `SDX65` before writing any file. Do not force-install on unrelated ODU models.

---

## Alternative: Offline PC Installer (PowerShell + Python)

Use this method when your ODU does not have active internet access (for example, before SIM setup):

### 1. Prerequisites

- Windows PowerShell (`5.1+` or `7+`) and Python `3.9+`
- Root SSH (default `192.168.225.1`) or root USB ADB access

```powershell
cd ODUŏ41
pip install -r requirements.txt
```

### 2. Deploy via SSH or ADB

```powershell
.\install.ps1 -Transport SSH -SshHost 192.168.225.1
```

Or via USB ADB:

```powershell
.\install.ps1 -Transport ADB -Serial <adb-serial>
```

Optional flags: `-SshUser root`, `-SshPort 22`, `-SshKeyPath C:\path	o\key`, `-AcceptNewHostKey`, `-DryRun`, `-Rollback`. When password auth is used, `deploy.py` prompts interactively via `getpass` — zero passwords are stored in this repository.

### 3. Verify or Roll Back from PC

```powershell
.erify.ps1 -Transport SSH -SshHost 192.168.225.1
.ollback.ps1 -Transport SSH -SshHost 192.168.225.1
```

For full architecture documentation, UBIFS capacity recovery steps, and SHA-256 manifests, see [JODU51741_NetCraft_Interface.md](JODU51741_NetCraft_Interface.md).

---

## Credits & License

- **Visual Design & Fonts:** Adapted from official OpenWrt **Argon Theme `v3.2.0`** ([https://github.com/jerrykuku/luci-theme-argon](https://github.com/jerrykuku/luci-theme-argon)), Copyright (C) `jerrykuku` and contributors, licensed under the **Apache License 2.0** ([`payload/licenses/LICENSE`](payload/licenses/LICENSE)).
- **Font Provenance:** `GoogleSans-Regular.woff2` and `TypoGraphica.woff2` redistributed cleanly per upstream `v3.2.0` (`htdocs/luci-static/argon/fonts/`, documented in [`payload/licenses/FONT_LICENSE.txt`](payload/licenses/FONT_LICENSE.txt)).
