#!/usr/bin/env bash
set -e

until curl --silent --fail http://127.0.0.1:5000/ >/dev/null; do
  sleep 1
done

exec chromium \
  --kiosk \
  --noerrdialogs \
  --disable-infobars \
  --disable-session-crashed-bubble \
  --password-store=basic \
  --touch-events=enabled \
  --disable-pinch \
  --force-device-scale-factor=1 \
  --overscroll-history-navigation=0 \
  http://127.0.0.1:5000/
