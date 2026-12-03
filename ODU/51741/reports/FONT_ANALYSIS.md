# JODU51741 NetCraft — Official OpenWrt Argon v3.2.0 Font & Typography Analysis

## 1. Upstream Reference Specification

- **Repository:** `https://github.com/jerrykuku/luci-theme-argon`
- **Checked-out Release Tag:** `v3.2.0` (`1917d2f`, released `2026-11-24`)
- **Upstream License:** Apache License 2.0 (`LICENSE`, `Makefile`)

Inspection of `less/fonts.less`, `less/theme.less`, `less/layout.less`, `less/sysauth.less`, and compiled `htdocs/luci-static/argon/css/base.css` + `admin.css` confirms that Argon v3.2.0 modernized its font stack away from legacy icon fonts (`argon.woff2`, removed in v3.x in favor of inline SVG icons per `htdocs/luci-static/argon/icon/README.md`) to:

```css
--font-family-sans-serif: "Google Sans", "Microsoft Yahei", "WenQuanYi Micro Hei", sans-serif, "Helvetica Neue", "Helvetica", "Hiragino Sans GB";
```

### Upstream WOFF2 Assets

| Asset File | Size (Bytes) | CSS `font-family` | Role in Argon v3.2.0 |
|---|---:|---|---|
| `GoogleSans-Regular.woff2` | 53,304 | `'Google Sans'` | Primary UI typography (body, navigation, headings, forms, tables, buttons, dialogs) |
| `TypoGraphica.woff2` | 14,284 | `'TypoGraphica'` | Sidebar & login brand wordmark (`NetCraft`) |

## 2. Offline Packaging & Serving Strategy on JODU51741

- Earlier prototypes embedded WOFF2 fonts as base64 `data:` URIs inside `argon-odu-light.css` (138,384 bytes).
- This release separates fonts into `/data/www/fonts/GoogleSans-Regular.woff2` and `/data/www/fonts/TypoGraphica.woff2`, cutting `argon-odu-light.css` down to **51,220 bytes**, enabling browser font caching, and preserving clean `@font-face` declarations with `font-display: swap` and `font-weight: 400 700`.
- Total deployed package footprint across `/data/www`: **176,121 bytes (~172 KiB)** across 6 files (2 CSS, 2 JS, 2 WOFF2).
- `lighttpd` (`/data/lighttpd.conf`) serves `/fonts/*.woff2` cleanly over HTTPS (`443`) with `HTTP 200` and zero external internet requests.

## 3. Readability Typography Scale & Computed Verification

Compared to the prior `14px` root / `0.85rem` (`11.9px`) body scale, the v3.2.0 NetCraft typography system restores crisp `16px` (`1rem`) root readability matching the user readability specification while increasing sidebar rail width from `15rem` (`240px`) to `15.75rem` (`252px`) so all submenu items fit on one line without truncation.

| UI Element | CSS Token / Rule | Target Range | Verified Live/Rendered Computed Size | Verified Computed Font Family |
|---|---|---|---:|---|
| Root / Body text (`body`) | `--argon-fs-body` (`1rem`) | 16px | `16px` (`lh: 24px`) | `"Google Sans"` |
| Brand Wordmark (`.spdDeviceType`) | `1.9rem` / `1.95rem` | — | `30.4px` / `31.2px` | `TypoGraphica` |
| Page Title (`#_mainContentTitle`) | `--argon-fs-page-title` (`1.4375rem`) | 22–24px | `23px` (`lh: 31.05px`) | `"Google Sans"` |
| Section / Modal Heading (`._banner`, `.dialog_modal_header`) | `--argon-fs-section` (`1.25rem`) | 20–22px | `20px` (`lh: 28px`) | `"Google Sans"` |
| Card Heading (`.cardViewTitle`) | `--argon-fs-card-title` (`1.1875rem`) | 18–20px | `19px` (`lh: 26.6px`) | `"Google Sans"` |
| Sidebar Top Navigation (`a.nav-link`) | `--argon-fs-body` (`1rem`) | 16px | `16px` (`lh: 22.4px`) | `"Google Sans"` |
| Sidebar Submenu Links | `--argon-fs-subnav` (`0.9375rem`) | 15–16px | `15px` (`lh: 21.75px`) | `"Google Sans"` |
| Form Labels (`.cardViewTd`) | `--argon-fs-body` (`1rem`) | 16px | `16px` (`lh: 23.2px`) | `"Google Sans"` |
| Inputs / Select Controls / Buttons | `--argon-fs-body` (`1rem`) | 16px | `16px` (`lh: 22.4–24px`) | `"Google Sans"` |
| Table Cell Values (`.cardViewText`, `td`) | `--argon-fs-subnav` (`0.9375rem`) | 15–16px | `15px` (`lh: 22.5px`) | `"Google Sans"` |
| Table Headers, Badges & Metadata | `--argon-fs-meta` (`0.84375rem`) | 13–14px | `13.5px` | `"Google Sans"` |

Edge CDP `document.fonts` inspection confirmed `Google Sans` (`loaded`) and `TypoGraphica` (`loaded`) with zero fallback to legacy `JioType` across tested screens (`login.html`, `net-status.html`, `cellular-settings.html`, `adm-user.html`, `net-odu.html`).
