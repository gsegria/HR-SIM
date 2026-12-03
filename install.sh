#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "[1/3] Installing system dependencies..."
sudo apt update
sudo apt install -y bluetooth bluez python3-dbus python3-gi python3-gi-cairo gir1.2-glib-2.0

echo "[2/3] Checking Python modules..."
python3 - <<'PY'
import dbus
from gi.repository import GLib
print("dbus-python and GLib imports OK")
PY

echo "[3/3] Making scripts executable..."
chmod +x main.py run.sh
echo "Installation complete."
echo "Run with: ./run.sh"
