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
