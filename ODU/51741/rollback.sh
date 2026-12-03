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
