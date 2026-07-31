#!/usr/bin/env bash
set -e
cd /home/pi/cocktail-kiosk
source .venv/bin/activate
export COCKTAIL_ADMIN_PIN="${COCKTAIL_ADMIN_PIN:-2468}"
gunicorn --workers 2 --bind 0.0.0.0:5000 app:app &
APP_PID=$!
trap 'kill "$APP_PID"' EXIT

until curl --silent --fail http://127.0.0.1:5000/ >/dev/null; do
  sleep 1
done

chromium --kiosk --noerrdialogs --disable-infobars \
  --disable-session-crashed-bubble http://127.0.0.1:5000/
