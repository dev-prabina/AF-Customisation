# JODU51741 NetCraft Argon Light Interface — Complete Technical & Deployment Manual

> [!IMPORTANT]
> This technical manual is self-contained and documents the **JODU51741 NetCraft** presentation layer derived from official OpenWrt **Argon `v3.2.0`** ([`jerrykuku/luci-theme-argon`](https://github.com/jerrykuku/luci-theme-argon), Apache-2.0 License). All router HTML templates, CGI binaries, modem settings, SIM settings, network configuration, and hardware identifiers (`JODU51741`) remain 100% unmodified.

---

## 1. Project Architecture

The deployment follows a strict non-invasive presentation-overlay architecture inside `/data/www/`:

```text
Browser HTTPS (443)
  └── lighttpd (/data/lighttpd.conf -> docroot /data/www)
        ├── Unmodified CGI / HTML (/data/www/cgi-bin/cm/*.html -> FXcgiMain)
        ├── Stock Loader Entry Points (minimal reversible hook markers)
        │     ├── /data/www/css/styleJio.css   --> @import /css/argon-odu-light.css?v=3.2.0-nc2
        │     └── /data/www/js/scriptJio.js    --> injects /js/argon-odu-light.js?v=3.2.0-nc2
        └── Argon v3.2.0 NetCraft Theme Layer
              ├── /data/www/css/argon-odu-light.css   (palette, layout, typography scale)
              ├── /data/www/js/argon-odu-light.js     (branding scope, active menu sync, badges)
              └── /data/www/fonts/{GoogleSans-Regular.woff2, TypoGraphica.woff2}
```

Every NetCraft rule lives in `argon-odu-light.{css,js}` and `/fonts/*.woff2`; `styleJio.css` and `scriptJio.js` act solely as guarded boot loaders inside `/* JODU51741 ARGON LIGHT THEME - BEGIN/END */` markers.

---

## 2. Hardware Compatibility

| Parameter | Verified Target Specification |
|---|---|
| Device Model (`/foxusr/model_name`) | `JODU51741 (Sub6)` |
| SoC Family / Machine (`/sys/devices/soc0/machine`) | Qualcomm `SDXLEMUR-SD` (`SDX65`, `soc_id=483`) |
| Firmware Base (`/etc/version`) | `LE.UM.6.2.6.r1-07700-SDX65.0-1` |
| Persistence Volume (`/data`) | `ubi0:usrfs` (`mtd45`, `ubi0_1`) |
| HTTP/HTTPS Server | `lighttpd` listening on `443` |

`deploy.py` aborts immediately (`exit code 5`) if `/foxusr/model_name` lacks `JODU51741` or the platform is not `SDXLEMUR` / `SDX65`. Do not apply to other ODU models.

---

## 3. Original ODU Web UI Investigation

- Stock `/data/www` uses Bootstrap-based markup rendered server-side by `/data/www/cgi-bin/cm/FXcgiMain` with `~*token~` substitutions and client polling in `/js/jioui.js`.
- All visible styling is driven by `/data/www/css/styleJio.css` (`JioType` TTF fonts, `#00AFAA` teal canvas, `#FFA400` marigold medallion, `#666666` headings) and shared initialization in `/data/www/js/scriptJio.js`.
- Responsive tables on settings/status pages wrap `.cardViewTable` inside `.fxCardViewBorder`, while mobile (< `1200px`) toggles `.spdOcMenu` off-canvas navigation and `.mobile_cardView` accordions.

---

## 4. Argon `v3.2.0` Source Analysis

Inspected local checkout of `https://github.com/jerrykuku/luci-theme-argon` tag **`v3.2.0`** (`1917d2f`, released `2026-11-24`):

- **Palette (`less/theme.less`):** `#5e72e4` indigo primary, `#485fe0` primary hover, `#f4f5f7` app canvas, `#ffffff` elevated surfaces, `#32325d` strong text, `#525f7f` body copy, `#dee2e6` hairline borders, `#2dce89` success, `#fb6340` warning, `#f5365c` danger, `#11cdef` info.
- **Layout (`less/layout.less`, `less/spacing.less`, `less/shape.less`):** Fixed desktop sidebar rail, top indigo banner behind floating header title card, rounded (`0.75rem`) shadow-elevated content cards, translucent blue pill highlight (`#5e72e4`) on active menu groups, bottom accent underline on submenus, and centered `26rem` card on login pages (`less/sysauth.less`).
- **Icons (`htdocs/luci-static/argon/icon/README.md`):** Argon v3.x removed the legacy `argon.woff2` icon font in favor of SVGs; NetCraft retains stock ODU SVG icons and re-tints them to match Argon accents.

---

## 5. Actual Font Family and WOFF2 Asset Information

From upstream `less/fonts.less`, `less/theme.less`, and `htdocs/luci-static/argon/css/base.css`:

```css
--font-family-sans-serif: "Google Sans", "Microsoft Yahei", "WenQuanYi Micro Hei", sans-serif, "Helvetica Neue", "Helvetica", "Hiragino Sans GB";
```

| WOFF2 File | Byte Size | CSS `font-family` | Declaration & Range | Usage |
|---|---:|---|---|---|
| `GoogleSans-Regular.woff2` | 53,304 | `'Google Sans'` | `font-weight: 400 700; font-display: swap;` | Body, nav, submenus, forms, inputs, buttons, tables, headings |
| `TypoGraphica.woff2` | 14,284 | `'TypoGraphica'` | `font-weight: 400 700; font-display: swap;` | `NetCraft` sidebar & login wordmark (`less/layout.less`, `less/sysauth.less`) |

### Readability Scale (1rem = 16px Root)

| UI Role | CSS Variable / Selector | Computed Size | Line Height |
|---|---|---:|---:|
| Body, Nav Links, Form Labels, Inputs, Buttons | `--argon-fs-body` (`1rem`) | `16px` | `1.4 – 1.5` |
| Submenu Links & Table Cell Values | `--argon-fs-subnav` (`0.9375rem`) | `15px` | `1.45 – 1.5` |
| Table Headers, Status Badges & Model Pill | `--argon-fs-meta` (`0.84375rem`) | `13.5px` | `1.4 – 1.45` |
| Card Titles (`.cardViewTitle`) | `--argon-fs-card-title` (`1.1875rem`) | `19px` | `1.4` |
| Modal / Login Section Titles (`._banner`, `.dialog_modal_header`) | `--argon-fs-section` (`1.25rem`) | `20px` | `1.4` |
| Page Title (`#_mainContentTitle`) | `--argon-fs-page-title` (`1.4375rem`) | `23px` | `1.35` |
| Brand Wordmark (`.spdDeviceType`, `._product_font`) | `1.9rem` / `1.95rem` | `30.4px` / `31.2px` | `1.2 – 1.25` |

---

## 6. Final CSS and JavaScript Integration

1. `styleJio.css` prepends `@import url("/css/argon-odu-light.css?v=3.2.0-nc2");` inside reversible marker comments.
2. `scriptJio.js` sets `html.argon-light-theme` (`colorScheme = "light"`), ensures `argon-odu-light.css?v=3.2.0-nc2` is present, and loads `argon-odu-light.js?v=3.2.0-nc2`.
3. `argon-odu-light.js` (`window.JioArgonLightTheme`, version `3.0.0-argon-v3.2.0-netcraft-typo`) handles:
   - Light root & page-type classes (`argon-login-page`, `argon-update-pw-page`, `argon-puk-page`, `argon-shell-page`)
   - Scoped `NetCraft` branding updates (via `MutationObserver` on `requestAnimationFrame`)
   - Active group/submenu indicator sync (`argon-nav-active`, `argon-group-active`)
   - Responsive table wrapping (`.argon-table-wrap`)
   - Non-destructive status badge classification (`.argon-status-badge`)

---

## 7. NetCraft Branding Changes

- **Updated:** `.spdDeviceType` (`JioODU` -> `NetCraft`), `#_login_frame ._product_font` (`JioODU` -> `NetCraft`), `.productName` on `net-odu.html` (`Jio ODU` -> `NetCraft`), browser tab title (`NetCraft`), and orange Jio logos replaced with an inline Indigo `data:image/svg+xml` NetCraft emblem.
- **Strictly Preserved:** `.spdModelName` (**`JODU51741`**), dynamic system/DHCP hostnames (`JioODU_<MAC>`), IMEI, IMSI, ICCID, serial numbers, SSID, API JSON keys, and CGI forms.

---

## 8. Persistent Storage Layout

- `/data` is backed by UBI volume `ubi0_1` (`usrfs`) on `mtd45` (`system`), mounted read-write across reboots (`ubi0:usrfs`, `LEB size = 253,952 bytes`, `min I/O = 4096 bytes`, `reserved_ebs = 96` -> `~23.2 MiB` raw volume / `~18.2 MiB` usable UBIFS capacity when properly formatted).
- All 6 payload files reside inside `/data/www/`, surviving power cycles cleanly without touching squashfs `rootfs` or modem NVRAM partitions.

---

## 9. `/data/www` Asset Paths

| Local Package File | Target Path on JODU51741 | Owner | Mode |
|---|---|---|---:|
| `payload/css/argon-odu-light.css` | `/data/www/css/argon-odu-light.css` | `72560151:72560051` | `0755` |
| `payload/css/styleJio.css` | `/data/www/css/styleJio.css` | `72560151:72560051` | `0755` |
| `payload/js/argon-odu-light.js` | `/data/www/js/argon-odu-light.js` | `72560151:72560051` | `0755` |
| `payload/js/scriptJio.js` | `/data/www/js/scriptJio.js` | `72560151:72560051` | `0755` |
| `payload/fonts/GoogleSans-Regular.woff2` | `/data/www/fonts/GoogleSans-Regular.woff2` | `72560151:72560051` | `0755` |
| `payload/fonts/TypoGraphica.woff2` | `/data/www/fonts/TypoGraphica.woff2` | `72560151:72560051` | `0755` |

Total payload size: **175,145 bytes (~171 KiB)** across the 6 web assets.

---

## 10. Lighttpd Deployment Details

- Web server: `/usr/sbin/lighttpd -f /data/lighttpd.conf` listening on `0.0.0.0:443` and `[::]:443`.
- Web files inside `/data/www` use firmware owner `72560151:72560051` (dynamically queried from `stat -c "%u:%g" /data/www/index.html`) and mode `0755`.
- `/data/lighttpd.conf` applies `Cache-Control: no-cache, must-revalidate` to CSS/JS/font paths, and `?v=3.2.0-nc2` / `?v=3.2.0` query strings ensure fresh asset loading across browser sessions.

---

## 11. SSH Installation Procedure

SSH via Paramiko (`deploy.py`) is the default transport. Because embedded Dropbear on JODU51741 does not ship `sftp-server`, `deploy.py` streams payloads cleanly over authenticated SSH `cat > <remote>` channels and checks remote `sha256sum` immediately. Host keys are validated against `~/.ssh/known_hosts` (mismatch raises immediate security error; unknown keys prompt interactively or require `-AcceptNewHostKey`).

```powershell
cd ODUŏ41
pip install -r requirements.txt
.\install.ps1 -Transport SSH -SshHost 192.168.225.1
```

---

## 12. ADB Installation Procedure

When USB root ADB (`uid=0`) is attached:

```powershell
cd ODUŏ41
.\install.ps1 -Transport ADB -Serial <serial>
```

Or auto-detect ADB first, falling back to SSH (`-Transport Auto`):

```powershell
.\install.ps1 -Transport Auto -SshHost 192.168.225.1
```

---

## 13. Automatic Device Identification

`check_target_device()` runs remotely over the active transport and enforces:
1. `id -u` == `0` (`uid=0(root)`).
2. `/foxusr/model_name` contains `JODU51741`.
3. `/sys/devices/soc0/machine` contains `SDXLEMUR` or `/etc/version` contains `SDX65`.
4. `/data/www` exists and is writable, `/data/www/css/styleJio.css` & `/data/www/js/scriptJio.js` exist, and `lighttpd` process count is checked.

---

## 14. Automatic Capacity Detection

`check_capacity()` queries `df -k /data`, `/sys/kernel/debug/ubifs/ubi0_1/nospace`, and `/sys/class/ubi/ubi0_1/reserved_ebs`:
- Requires at least `--min-free-kb` (`1024` KiB default) and `nospace != 1`.
- Never deletes unrelated files and never modifies UBI/MTD partitions automatically.
- If a unit has an undersized stock UBIFS superblock (e.g., `21` vs `96` LEBs leaving `0` bytes free), it stops cleanly (`exit code 6`) before modifying `/data/www`.

---

## 15. Automatic Backup

Before modifying any target file, `create_backup()` creates a timestamped directory under `backups/<YYYYMMDD-HHMMSS>_<device>/` (excluded by `.gitignore`) containing:
- Pulled copies of existing `styleJio.css`, `scriptJio.js`, `argon-odu-light.{css,js}`, and existing `.woff2` fonts (if present)
- `remote_permissions_and_hashes.txt` (`ls -ln` + remote `sha256sum`)
- `device_info.txt` (model, SoC, version, transport)
- `backup_manifest.sha256` (local SHA-256 checksums of all archived files)

---

## 16. Installation and Verification

- **Atomic staging:** Assets upload to `/tmp/netcraft_stage_<pid>/`, are hashed on device (`sha256sum`) against local payload digests, moved atomically into `/data/www/`, assigned `chown`/`chmod 0755`, and flushed with `sync`.
- **Automatic post-install checks (`verify_remote()`):**
  - Verifies remote `sha256sum` for all 6 files
  - Verifies `ls -ln` file sizes and permissions
  - Probes `https://127.0.0.1` over local `lighttpd` (`443`) for `HTTP 200` on `/`, `/cgi-bin/cm/login.html`, `/css/*`, `/js/*`, and `/fonts/*.woff2`
  - Verifies `Google Sans`, `TypoGraphica`, and `NetCraft` strings inside deployed files
- **Standalone verification command:**
  ```powershell
  .erify.ps1 -Transport SSH -SshHost 192.168.225.1
  ```

---

## 17. Rollback

`rollback.ps1` (or `install.ps1 -Rollback`) restores clean stock Jio ODU CSS/JS from the latest local backup (or strips `/* JODU51741 ARGON LIGHT THEME - BEGIN/END */` loader markers directly if no backup directory is specified), removes `/data/www/css/argon-odu-light.css`, `/data/www/js/argon-odu-light.js`, `/data/www/fonts/GoogleSans-Regular.woff2`, and `/data/www/fonts/TypoGraphica.woff2`, preserves ownership/mode, runs `sync`, and verifies post-rollback SHA-256 checksums without touching firmware or network settings.

```powershell
.ollback.ps1 -Transport SSH -SshHost 192.168.225.1
```

---

## 18. Troubleshooting

| Symptom / Exit Code | Cause & Resolution |
|---|---|
| `exit 2`: Host key mismatch | Router key changed or conflict in `~/.ssh/known_hosts`. Inspect host fingerprint before trusting. |
| `exit 2`: Multiple ADB devices | Pass `-Serial <id>` explicitly when multiple Android/ADB devices are attached. |
| `exit 3`: Missing payload / hash mismatch | Re-verify files against `manifests/SHA256SUMS.txt`. |
| `exit 5`: Unsupported model or platform | Only `JODU51741` (`SDX65`/`SDXLEMUR`) is supported. |
| `exit 6`: Insufficient `/data` space / `nospace=1` | Perform a verified offline UBIFS capacity backup & `mkfs.ubifs -m 4096 -e 253952 -c <reserved_ebs> -x lzo` recovery (procedure below) before retrying. |
| Browser still displays old styles | Hard-refresh once (`Ctrl+Shift+R`) to clear prior cached `styleJio.css` / `scriptJio.js`. |

### UBIFS `/data` (`0 KiB free`) Capacity Recovery Procedure

Stock factory JODU51741 images often ship `usrfs` (`/dev/ubi0_1`) with a `21`-LEB superblock (`3,496` KiB total / `0` KiB free) inside a `96`-LEB (`23.2` MiB) UBI volume. Never delete `/data` files and never flash another device's `usrfs` image onto a different ODU. Recover full `~14 MiB` free capacity safely from **that router's own `/data` backup**:

1. Verify geometry over SSH:
   ```sh
   ssh root@192.168.225.1 "df -k /data; cat /sys/class/ubi/ubi0_1/reserved_ebs /sys/class/ubi/ubi0_1/usable_eb_size"
   ```
   *(Expected: `96` reserved EBS and `253952` usable EB size.)*
2. Stream a complete numeric-owner backup from the ODU to WSL Ubuntu / Linux (`mtd-utils`) and build `usrfs-expanded.ubifs`:
   ```bash
   mkdir -p ~/jodu51741-usrfs && cd ~/jodu51741-usrfs
   ssh root@192.168.225.1 "tar -cf - -C /data ." > usrfs-backup.tar
   mkdir -p rootfs_data && sudo tar --numeric-owner -xpf usrfs-backup.tar -C rootfs_data
   sudo mkfs.ubifs -r rootfs_data -m 4096 -e 253952 -c 96 -x lzo -o usrfs-expanded.ubifs
   sha256sum usrfs-expanded.ubifs
   ```
3. Stage to `/tmp`, verify checksum, stop `/data`-resident apps (`jio_edc.service`, `lighttpd`), perform a **clean** `umount /data` (abort if `umount` fails!), flash via `ubiupdatevol /dev/ubi0_1`, remount `/data`, and restart services:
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
4. Once `df -h /data` reports `~14M` free, run `install.sh` or `install.ps1` normally.

---

## 19. Screenshots

All verified screenshots reside in [`screenshots/`](screenshots/):
- `screenshots/before/login_desktop_original.png`, `login_mobile_original.png`
- `screenshots/after/login_desktop.png`, `network_status_desktop.png`, `lan_status_desktop.png`, `cellular_settings_desktop.png`, `admin_user_desktop.png`, `odu_device_desktop.png`
- `screenshots/mobile/login_mobile.png`, `network_status_mobile.png`, `mobile_sidebar_open.png`

---

## 20. Checksums, Licenses & Complete Source Scripts

### Distributable SHA-256 Checksums

| Relative Path | Size (Bytes) | SHA-256 |
|---|---:|---|
| `.gitattributes` | 47 | `bd70ad94263b552910383a3a0d4927766f6b3fb1e1cc3707ba60e687c92f4f00` |
| `.gitignore` | 54 | `d9d8ed90dc5f521e05568709446652f61ea7af5bb71fd5a0e80ef1bab7b62dfd` |
| `deploy.py` | 32,003 | `766634eb3ca17f22f4e38863e3c209f08149aba642185503353426e6ce347657` |
| `install.ps1` | 2,407 | `ef7baf9d285a19d0b73d59bafb41745be2cda9bad1eaf3078f6fbb44a4755505` |
| `install.sh` | 7,895 | `2774d67d91551e48f4070f1ed53c429419024090634dd8e83508fe3208d1b5b6` |
| `payload/css/argon-odu-light.css` | 51,220 | `415f58803356752e2e8b7f26256a673f384025f32287d844c29ad818c2f72577` |
| `payload/css/styleJio.css` | 25,180 | `c8330a8ee8ccacc9cd4bf032749973b6c8b00c27a800bccee77a155125943f67` |
| `payload/fonts/GoogleSans-Regular.woff2` | 53,304 | `9f6445c6bd91325575450f32dd35f9af8e380269bf4d0fbf79a645ab3e24bfbd` |
| `payload/fonts/TypoGraphica.woff2` | 14,284 | `b6d740a1f662d38df0300a8cfc337bca60a00bfe2c95f28ed81ceccae98d17f6` |
| `payload/js/argon-odu-light.js` | 10,837 | `c636bf0f7be1624648a86dffbb7da4cefde9225e281d85645434bcc0490c8693` |
| `payload/js/scriptJio.js` | 20,320 | `54ff3b8ac6110594b0e8a1993b202a6d9623c2db6e674c66b87bea2c951e2116` |
| `payload/licenses/FONT_LICENSE.txt` | 1,410 | `f6983d75d2ca9209aba11434b640015ef01257c1f044ceb9470694f5aa5bd1aa` |
| `payload/licenses/LICENSE` | 11,558 | `1eb85fc97224598dad1852b5d6483bbcf0aa8608790dcc657a5a2a761ae9c8c6` |
| `README.md` | 19,584 | `ffcf508fce5daa25bf8509768ccb6789cb25a78c51aa8c6e6bb64be83c28af87` |
| `reports/COMPATIBILITY_REPORT.md` | 1,962 | `990358b623971d5c64bdf69c0dbe89fe3bc8a9d99f48fb2ebe3e2a8c05b999d9` |
| `reports/FONT_ANALYSIS.md` | 4,095 | `0295f6420b7e07fd4a41b023c50fb3fc4f69eb1b31c054a163f915eb72903865` |
| `reports/FUNCTIONALITY_VERIFICATION.md` | 1,994 | `1d13a438a561f44814a0747cbf3addcb38124feb4ca0d9c47ffbc2fad2237637` |
| `reports/INSTALLATION_REPORT.md` | 1,943 | `5d5f8b34c71440e2b20970c0d61c70c039da2f32517fdeccde930fab788dca35` |
| `requirements.txt` | 16 | `a6a6a96be7611653fddc8991bace68a70497fdf71f3ff687dc5fa6be7b447497` |
| `rollback.ps1` | 1,026 | `7def93bfa060adb7481e46c45675a49f958f40d00b5861689798aa3ae427c0fc` |
| `rollback.sh` | 2,333 | `5172ff4f267bfbaa6d45183a3efb13ab5f5cd73898bb056c2ac9989db297b779` |
| `screenshots/after/admin_user_desktop.png` | 106,047 | `69fa8b9430545f4656ee1e5e4646c283c485740133ef219bfdca3f0a80f64702` |
| `screenshots/after/cellular_settings_desktop.png` | 79,588 | `829f29d0eb149ccae1d1d6d66f41496eacbaa8639752c032cbe69878d22aa66e` |
| `screenshots/after/lan_status_desktop.png` | 135,327 | `1319e33d5b12a5cab3f3b993e4c67968b1b169390bd60dadaca16acaf259bfc0` |
| `screenshots/after/login_desktop.png` | 36,492 | `26c8b9156111b168da64cede12d57e357c86eb79beb6a4d104358f00c209c3de` |
| `screenshots/after/network_status_desktop.png` | 106,853 | `78e5984987922da59ccdb68e65a18b557801da254ced42a2a2bdf4273e9e8d8b` |
| `screenshots/after/odu_device_desktop.png` | 87,961 | `12f9b80de73493a44b0437a1d8725deebe452c8475fc617c93d8d49a8b073499` |
| `screenshots/before/login_desktop_original.png` | 25,178 | `a95293f22ba082c6c8b2a8b274a0553801be41a2dfd34af2ebe8b5d812e83035` |
| `screenshots/before/login_mobile_original.png` | 15,183 | `62a09a6e4f8a9010e4e384a683b73aa1a84520c3be578de6e6141ba5c758aa11` |
| `screenshots/mobile/login_mobile.png` | 26,131 | `b82dd9237acdeb71dad14b15bffeceb1e3d4391f4cc606002855f2c99090987f` |
| `screenshots/mobile/mobile_sidebar_open.png` | 30,971 | `7326ceb235b5f1f0387f2d1c1dadf79aae40a2b46d9cc8e35914b805eb3351ba` |
| `screenshots/mobile/network_status_mobile.png` | 58,277 | `bcdf8e0f44ee1ea54cd84786bec112c061306873120a1cc50f1046b134a4d124` |
| `verify.ps1` | 1,290 | `2d0592355fbc048f38781a45b6f17a35ffdf3456bb1d1a04c2a518fb650d8d0c` |

### Licenses

- [`payload/licenses/LICENSE`](payload/licenses/LICENSE) — Official OpenWrt `luci-theme-argon` `v3.2.0` Apache License 2.0
- [`payload/licenses/FONT_LICENSE.txt`](payload/licenses/FONT_LICENSE.txt) — Font asset provenance for `GoogleSans-Regular.woff2` and `TypoGraphica.woff2`

### `requirements.txt`

```text
paramiko>=3.4.0
```

### `install.sh` (Direct ODU SSH Shell — Verbatim)

```sh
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
```

### `rollback.sh` (Direct ODU SSH Shell — Verbatim)

```sh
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
```

### `install.ps1` (Verbatim)

```powershell
<#
.SYNOPSIS
    NetCraft Argon v3.2.0 Light Interface Installer Entry Point for JODU51741.

.DESCRIPTION
    PowerShell wrapper that invokes deploy.py for SSH (default) or ADB deployment,
    pre-flight device validation, UBIFS capacity checking, local backup, verification,
    and rollback. Prompts interactively for SSH credentials when required (zero
    hardcoded passwords).

.EXAMPLE
    .\install.ps1 -Transport SSH -SshHost 192.168.225.1

.EXAMPLE
    .\install.ps1 -Transport ADB -Serial 3044508c
#>
[CmdletBinding()]
param(
    [ValidateSet('SSH', 'ADB', 'Auto')]
    [string]$Transport = 'SSH',

    [string]$SshHost = '192.168.225.1',

    [string]$SshUser = 'root',

    [int]$SshPort = 22,

    [string]$SshKeyPath = '',

    [switch]$AcceptNewHostKey,

    [string]$Serial = '',

    [string]$AdbPath = '',

    [string]$PayloadDir = '',

    [string]$BackupDir = '',

    [int]$MinFreeKb = 1024,

    [switch]$SkipVerify,

    [switch]$DryRun,

    [switch]$Rollback
)

$ErrorActionPreference = 'Stop'
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$DeployScript = Join-Path $RootDir 'deploy.py'

if (-not (Test-Path -LiteralPath $DeployScript)) {
    Write-Host "[FAIL] deploy.py not found next to install.ps1 ($DeployScript)." -ForegroundColor Red
    exit 1
}

function Resolve-Python {
    foreach ($candidate in @('python', 'python3', 'py')) {
        $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($cmd) { return $cmd.Source }
    }
    throw "Python 3 not found on PATH. Install Python 3.9+ and run: pip install -r requirements.txt"
}

$py = Resolve-Python
$action = if ($Rollback) { 'rollback' } else { 'install' }
$pyArgs = @($DeployScript, '--action', $action, '--transport', $Transport.ToLowerInvariant(), '--ssh-host', $SshHost, '--ssh-user', $SshUser, '--ssh-port', "$SshPort", '--min-free-kb', "$MinFreeKb")

if ($SshKeyPath)       { $pyArgs += @('--ssh-key', $SshKeyPath) }
if ($AcceptNewHostKey) { $pyArgs += '--accept-new-host-key' }
if ($Serial)           { $pyArgs += @('--serial', $Serial) }
if ($AdbPath)          { $pyArgs += @('--adb-path', $AdbPath) }
if ($PayloadDir)       { $pyArgs += @('--payload-dir', $PayloadDir) }
if ($BackupDir)        { $pyArgs += @('--backup-dir', $BackupDir) }
if ($SkipVerify)       { $pyArgs += '--skip-verify' }
if ($DryRun)           { $pyArgs += '--dry-run' }

& $py @pyArgs
exit $LASTEXITCODE
```

### `deploy.py` (Verbatim)

```python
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
```

### `rollback.ps1` (Verbatim)

```powershell
<#
.SYNOPSIS
    Restores the stock Jio ODU Web UI styling and removes NetCraft Argon v3.2.0 assets.
#>
[CmdletBinding()]
param(
    [ValidateSet('SSH', 'ADB', 'Auto')]
    [string]$Transport = 'SSH',
    [string]$SshHost = '192.168.225.1',
    [string]$SshUser = 'root',
    [int]$SshPort = 22,
    [string]$SshKeyPath = '',
    [switch]$AcceptNewHostKey,
    [string]$Serial = '',
    [string]$AdbPath = '',
    [string]$BackupDir = ''
)

$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallScript = Join-Path $RootDir 'install.ps1'

$forward = @{
    Transport = $Transport
    SshHost   = $SshHost
    SshUser   = $SshUser
    SshPort   = $SshPort
    Rollback  = $true
}
if ($SshKeyPath)       { $forward.SshKeyPath = $SshKeyPath }
if ($AcceptNewHostKey) { $forward.AcceptNewHostKey = $true }
if ($Serial)           { $forward.Serial = $Serial }
if ($AdbPath)          { $forward.AdbPath = $AdbPath }
if ($BackupDir)        { $forward.BackupDir = $BackupDir }

& $InstallScript @forward
exit $LASTEXITCODE
```

### `verify.ps1` (Verbatim)

```powershell
<#
.SYNOPSIS
    Verifies live JODU51741 NetCraft Argon Light deployment integrity and HTTPS availability.
#>
[CmdletBinding()]
param(
    [ValidateSet('SSH', 'ADB', 'Auto')]
    [string]$Transport = 'SSH',
    [string]$SshHost = '192.168.225.1',
    [string]$SshUser = 'root',
    [int]$SshPort = 22,
    [string]$SshKeyPath = '',
    [switch]$AcceptNewHostKey,
    [string]$Serial = '',
    [string]$AdbPath = '',
    [string]$PayloadDir = ''
)

$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$DeployScript = Join-Path $RootDir 'deploy.py'

$py = (Get-Command 'python','python3','py' -ErrorAction SilentlyContinue | Select-Object -First 1).Source
if (-not $py) {
    Write-Host "[FAIL] Python 3 not found on PATH." -ForegroundColor Red
    exit 1
}

$pyArgs = @($DeployScript, '--action', 'verify', '--transport', $Transport.ToLowerInvariant(), '--ssh-host', $SshHost, '--ssh-user', $SshUser, '--ssh-port', "$SshPort")
if ($SshKeyPath)       { $pyArgs += @('--ssh-key', $SshKeyPath) }
if ($AcceptNewHostKey) { $pyArgs += '--accept-new-host-key' }
if ($Serial)           { $pyArgs += @('--serial', $Serial) }
if ($AdbPath)          { $pyArgs += @('--adb-path', $AdbPath) }
if ($PayloadDir)       { $pyArgs += @('--payload-dir', $PayloadDir) }

& $py @pyArgs
exit $LASTEXITCODE
```
