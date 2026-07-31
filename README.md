# Raspberry Pi Cocktail Kiosk

A local, touch-friendly cocktail display with a phone-accessible menu manager.

For the easiest Raspberry Pi installation, see
[CLIENT_QUICK_START.md](CLIENT_QUICK_START.md). The client only needs to run:

```bash
bash install-on-pi.sh
```

For complete setup and maintenance instructions, see
[CLIENT_DOWNLOAD_AND_SETUP.md](CLIENT_DOWNLOAD_AND_SETUP.md).

## Features

- Full-screen cocktail grid and detail pages
- Large touch targets for a 5-inch display
- Phone upload page at `/admin`
- Local SQLite storage; no cloud or internet needed
- Automatic photo rotation, resizing, and WebP conversion
- PIN-protected uploads, editing, photo replacement, and deletion
- Raspberry Pi kiosk startup files included

## Try it on a computer

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Raspberry Pi/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`. The manager is at `http://localhost:5000/admin`.
The starter PIN is `2468`. Set `COCKTAIL_ADMIN_PIN` before starting the app to
change it.

## Install on Raspberry Pi OS

Use Raspberry Pi OS Desktop (64-bit). Copy this folder to
`/home/pi/cocktail-kiosk`, then:

```bash
cd /home/pi/cocktail-kiosk
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
chmod +x scripts/start-kiosk.sh
```

Test with `python app.py`, then open `http://127.0.0.1:5000`.

To start it automatically:

```bash
sudo cp cocktail-kiosk.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now cocktail-kiosk.service
```

If your Raspberry Pi username is not `pi`, replace `/home/pi` and `User=pi` in
both startup files first. Change `Environment=COCKTAIL_ADMIN_PIN=2468` in the
service file to a private PIN.

## Upload from a phone

### Easiest: same Wi-Fi

Connect the phone and Pi to the same Wi-Fi. On the Pi run:

```bash
hostname -I
```

If it shows `192.168.1.50`, open `http://192.168.1.50:5000/admin` on the phone.

### Pi hotspot (works without a router)

Raspberry Pi OS Bookworm uses NetworkManager. Create a hotspot:

```bash
sudo nmcli device wifi hotspot ifname wlan0 con-name CocktailHotspot \
  ssid CocktailMenu password "ChooseAStrongPassword"
sudo nmcli connection modify CocktailHotspot connection.autoconnect yes
```

Connect the phone to **CocktailMenu**, then open:

`http://10.42.0.1:5000/admin`

To switch back to normal Wi-Fi:

```bash
sudo nmcli connection down CocktailHotspot
sudo nmcli device wifi connect "YOUR_WIFI_NAME" password "YOUR_WIFI_PASSWORD"
```

Do not expose port 5000 directly to the public internet. The admin page is
designed for a trusted local Wi-Fi or hotspot.
