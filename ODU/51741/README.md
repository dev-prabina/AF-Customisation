# JODU51741 NetCraft Argon Light Interface

A non-destructive, presentation-only **Light Mode** Web UI theme and autonomous SSH/ADB deployment package for the **JODU51741** Outdoor Unit (Qualcomm Snapdragon X65 / `SDXLEMUR-SD`), adapted from official OpenWrt **Argon `v3.2.0`** ([`jerrykuku/luci-theme-argon`](https://github.com/jerrykuku/luci-theme-argon)) with **NetCraft** visual branding and offline-bundled WOFF2 typography.

---

## Main Features

- **Official OpenWrt Argon `v3.2.0` Light Design:** Clean `#f4f5f7` canvas, elevated `#ffffff` cards, `#5e72e4` Indigo header & active navigation accents, crisp `#dee2e6` borders, and semantic status badges.
- **Official Argon Typography & Local Fonts:** Uses Argon `v3.2.0`'s native `--font-family-sans-serif` stack (`Google Sans`) and `TypoGraphica` wordmark font, bundled offline under `/data/www/fonts/` (`16px` body/nav/inputs, `15px` submenus/table cells, `19px` card titles, `23px` page titles).
- **NetCraft Visual Branding:** Replaces visible `"JioODU"` branding and marigold logos with clean **NetCraft** typography and an Indigo SVG emblem.
- **Original Hardware & Backend Preserved:** Retains **`JODU51741`** hardware model identification, dynamic device hostnames, and 100% of original HTML templates, CGI binaries (`FXcgiMain`), cellular/eSIM/SIM settings, firewall rules, and administration features untouched.
- **Responsive Desktop & Mobile Views:** Tested at `1440x900` (desktop fixed `252px` sidebar rail) and `390x844` (mobile top bar, off-canvas drawer, collapsible cards) with zero horizontal overflow.
- **100% Offline Capable:** Zero external CDN, Google Fonts, or internet dependencies.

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

> **Important:** `install.ps1` / `deploy.py` explicitly verifies `JODU51741` and `SDX65` before writing any file. Do not attempt to force-install this package on unrelated ODU or router models.

---

## Quick Installation (SSH — Recommended)

### 1. Prerequisites

- Windows PowerShell (`5.1+` or `7+`) and Python `3.9+`
- Root SSH access to the JODU51741 management interface (default `192.168.225.1`)

Install Python SSH dependency (`paramiko`):

```powershell
cd ODU\51741
pip install -r requirements.txt
```

### 2. Deploy via SSH

```powershell
.\install.ps1 -Transport SSH -SshHost 192.168.225.1
```

Optional parameters:
- `-SshUser root` (default: `root`), `-SshPort 22` (default: `22`), `-SshKeyPath C:\path\to\key`
- `-AcceptNewHostKey` (trust and save unknown host keys into `~/.ssh/known_hosts`; key mismatches always abort cleanly)
- `-DryRun` (runs hardware checks, UBIFS capacity verification, and local backup without modifying the router)

When key authentication is not configured, `deploy.py` prompts interactively for the SSH password using `getpass` — zero passwords are stored anywhere in the repository.

### Alternative Transport: USB ADB

If USB root ADB (`uid=0`) is active on the unit:

```powershell
.\install.ps1 -Transport ADB -Serial <adb-serial>
```

---

## Verification, Backup & Recovery

1. **Automatic Pre-Install Backup:** Before writing any file, the installer archives existing CSS, JS, loader files, file permissions/ownership (`stat`/`ls -ln`), and SHA-256 checksums locally under `backups/<timestamp>_<target>/` (ignored by Git).
2. **UBIFS Capacity Protection:** Checks `df -k /data`, `reserved_ebs`, and UBIFS `nospace` status before staging; aborts safely without deleting unrelated files or touching UBI volumes if space is insufficient.
3. **Verify Live Deployment:**
   ```powershell
   .\verify.ps1 -Transport SSH -SshHost 192.168.225.1
   ```
4. **Automatic Rollback to Stock Jio UI:**
   ```powershell
   .\rollback.ps1 -Transport SSH -SshHost 192.168.225.1
   ```
   Or via `install.ps1`:
   ```powershell
   .\install.ps1 -Transport SSH -SshHost 192.168.225.1 -Rollback
   ```

For deep architecture notes, UBIFS recovery details, full script listings, and SHA-256 manifests, see [JODU51741_NetCraft_Interface.md](JODU51741_NetCraft_Interface.md).

---

## Credits & License

- **Visual Design & Fonts:** Adapted from official OpenWrt **Argon Theme `v3.2.0`** ([https://github.com/jerrykuku/luci-theme-argon](https://github.com/jerrykuku/luci-theme-argon)), Copyright (C) `jerrykuku` and contributors, licensed under the **Apache License 2.0** ([`payload/licenses/LICENSE`](payload/licenses/LICENSE)).
- **Font Provenance:** `GoogleSans-Regular.woff2` and `TypoGraphica.woff2` redistributed cleanly per upstream `v3.2.0` (`htdocs/luci-static/argon/fonts/`, documented in [`payload/licenses/FONT_LICENSE.txt`](payload/licenses/FONT_LICENSE.txt)).
