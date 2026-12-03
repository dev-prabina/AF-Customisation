# JODU51741 NetCraft — Functionality & Visual Verification Report

## 1. Live Device Endpoint Verification (`https://127.0.0.1:8443` via ADB Forward -> `443`)

| Endpoint | HTTP Code | Response Size (Bytes) | Result |
|---|---:|---:|---|
| `/cgi-bin/cm/login.html` | `200` | 14,368 | Passed (unchanged HTML) |
| `/css/styleJio.css` | `200` | 25,180 | Passed |
| `/css/argon-odu-light.css?v=3.2.0-nc2` | `200` | 51,220 | Passed |
| `/js/scriptJio.js` | `200` | 20,320 | Passed |
| `/js/argon-odu-light.js?v=3.2.0-nc2` | `200` | 10,837 | Passed |
| `/fonts/GoogleSans-Regular.woff2?v=3.2.0` | `200` | 53,304 | Passed |
| `/fonts/TypoGraphica.woff2?v=3.2.0` | `200` | 14,284 | Passed |

## 2. Browser Rendering & Layout Integrity (Microsoft Edge Headless CDP)

Inspected on desktop (`1440x900`) and mobile (`390x844`) across live `login.html` and full template-rendered shell views (`net-status.html`, `cellular-settings.html`, `adm-user.html`, `net-odu.html`):

- **Active JS Theme Version:** `3.0.0-argon-v3.2.0-netcraft-typo`
- **Branding Isolation:**
  - Browser tab title & visible product wordmark render `NetCraft`.
  - Sidebar model pill `.spdModelName` preserves exact hardware identifier `JODU51741`.
  - Dynamic hostnames (e.g., `JioODU_D3E4F5`), IMEI, SIM, and backend tokens remain completely untouched.
- **Font Loading:**
  - `document.fonts` reports `Google Sans` (`loaded`) and `TypoGraphica` (`loaded`).
  - Zero asset fetch errors (only the pre-existing stock router `/favicon.ico` 404).
- **Zero Overflow & Clipping:**
  - `document.documentElement.scrollWidth === window.innerWidth` (`1440 == 1440` desktop; `390 == 390` mobile) across all tested pages.
  - Zero clipped submenu items (`clippedSub: []`), including long labels such as `Local Area Network` and `UPnP & Port Forwarding`.
- **Unmodified Backend Scope:**
  - Zero changes made to `/data/www/cgi-bin/**`, `FXcgiMain`, `lighttpd.conf`, `jioui.js`, modem/SIM/network/firewall configurations, or rootfs partitions.
