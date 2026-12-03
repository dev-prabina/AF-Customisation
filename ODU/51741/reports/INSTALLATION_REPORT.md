# JODU51741 NetCraft — Live Installation Report

## 1. Deployment Target Summary

- **Model:** `JODU51741 (Sub6)`
- **SoC / Firmware:** Qualcomm `SDXLEMUR-SD` (`SDX65`), `LE.UM.6.2.6.r1-07700-SDX65.0-1`
- **Transport Used:** ADB (`3044508c`, `uid=0(root)`)
- **Web Server / Root:** `lighttpd` (HTTPS port `443`), document root `/data/www`
- **Installer Script:** `install.ps1`

## 2. Pre-Deployment Storage & Backup Verification

- `/data` (`ubi0:usrfs`, `96` LEBs) reported **14,012 KiB available** (`25%` used) before deployment (`threshold: 1024 KiB`).
- Timestamped backup created automatically before staging:
  `backups\20261204-002922_3044508c\` (6 files backed up + `backup_manifest.sha256` + `remote_state.txt` + `device_info.txt`).

## 3. Deployed Files & Post-Install Verification

All files staged atomically under `/tmp/netcraft_stage_*`, verified by SHA-256 prior to commit, moved into `/data/www/`, assigned firmware-matching ownership `72560151:72560051` and mode `0755`, flushed with `sync`, and verified post-install via `verify.ps1`:

| Remote Path on JODU51741 | Size (Bytes) | Owner | Mode | HTTPS Status (`127.0.0.1:443`) | Status |
|---|---:|---|---|---:|---|
| `/data/www/css/argon-odu-light.css` | 51,220 | `72560151:72560051` | `0755` | `200` | Verified |
| `/data/www/css/styleJio.css` | 25,180 | `72560151:72560051` | `0755` | `200` | Verified |
| `/data/www/js/argon-odu-light.js` | 10,837 | `72560151:72560051` | `0755` | `200` | Verified |
| `/data/www/js/scriptJio.js` | 20,320 | `72560151:72560051` | `0755` | `200` | Verified |
| `/data/www/fonts/GoogleSans-Regular.woff2` | 53,304 | `72560151:72560051` | `0755` | `200` | Verified |
| `/data/www/fonts/TypoGraphica.woff2` | 14,284 | `72560151:72560051` | `0755` | `200` | Verified |

- Post-install `/data` filesystem usage: `18.2M` total, `4.5M` used, `13.7M` free (`25%` used).
- Web root root index `/` returned `HTTP 200` over HTTPS (`127.0.0.1:443`).
