#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
WF_DIR="$ROOT_DIR/workflow"
OUT_FILE="$ROOT_DIR/Ghostty-SSH.alfredworkflow"

chmod +x "$WF_DIR/list_servers.py" "$WF_DIR/connect.py" "$WF_DIR/ssh_login.exp"

# Export Ghostty app icon if icon.png does not exist yet
if [ ! -f "$WF_DIR/icon.png" ] && [ -f "/Applications/Ghostty.app/Contents/Resources/Ghostty.icns" ]; then
    sips -s format png "/Applications/Ghostty.app/Contents/Resources/Ghostty.icns" -Z 256 --out "$WF_DIR/icon.png" >/dev/null 2>&1 || true
elif [ ! -f "$WF_DIR/icon.png" ] && [ -f "/Applications/Ghostty.app/Contents/Resources/AppIcon.icns" ]; then
    sips -s format png "/Applications/Ghostty.app/Contents/Resources/AppIcon.icns" -Z 256 --out "$WF_DIR/icon.png" >/dev/null 2>&1 || true
fi

rm -f "$OUT_FILE"
(
    cd "$WF_DIR"
    zip -r "$OUT_FILE" . -x "*.DS_Store" "__pycache__/*" "*.pyc"
)

echo "Built: $OUT_FILE"
