#!/usr/bin/env bash
set -euo pipefail

if [[ "$(uname -s)" != "Linux" ]] || ! grep -qi "raspberry pi" /proc/device-tree/model 2>/dev/null; then
  echo "This installer must be run on a Raspberry Pi."
  exit 1
fi

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PI_USER="${SUDO_USER:-$USER}"
PI_HOME="$(getent passwd "$PI_USER" | cut -d: -f6)"
SERVICE_FILE="/etc/systemd/system/cocktail-kiosk.service"
AUTOSTART_DIR="$PI_HOME/.config/labwc"
AUTOSTART_FILE="$AUTOSTART_DIR/autostart"
AUTOSTART_COMMAND="$PROJECT_DIR/scripts/start-browser.sh &"

echo
echo "Installing Right Hand Cocktail Kiosk..."
echo "Project: $PROJECT_DIR"
echo "User:    $PI_USER"
echo

sudo apt update
sudo apt install -y python3-venv python3-pip chromium curl

python3 -m venv "$PROJECT_DIR/.venv"
"$PROJECT_DIR/.venv/bin/pip" install --upgrade pip
"$PROJECT_DIR/.venv/bin/pip" install -r "$PROJECT_DIR/requirements.txt"

chmod +x "$PROJECT_DIR/scripts/start-browser.sh" "$PROJECT_DIR/scripts/start-kiosk.sh"

SERVICE_TMP="$(mktemp)"
trap 'rm -f "$SERVICE_TMP"' EXIT
cat > "$SERVICE_TMP" <<EOF
[Unit]
Description=Right Hand cocktail touchscreen kiosk
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$PI_USER
Environment=COCKTAIL_ADMIN_PIN=2468
WorkingDirectory=$PROJECT_DIR
ExecStart=$PROJECT_DIR/.venv/bin/gunicorn --workers 2 --bind 0.0.0.0:5000 app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

sudo install -m 0644 "$SERVICE_TMP" "$SERVICE_FILE"
sudo systemctl daemon-reload
sudo systemctl enable --now cocktail-kiosk.service

mkdir -p "$AUTOSTART_DIR"
touch "$AUTOSTART_FILE"
if ! grep -Fqx "$AUTOSTART_COMMAND" "$AUTOSTART_FILE"; then
  printf '\n%s\n' "$AUTOSTART_COMMAND" >> "$AUTOSTART_FILE"
fi

echo
echo "Installation complete."
echo "Admin PIN: 2468"
echo
echo "Rebooting in 5 seconds. Press Ctrl+C to cancel."
sleep 5
sudo reboot
