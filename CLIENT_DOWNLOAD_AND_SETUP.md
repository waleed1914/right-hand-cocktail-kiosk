# Right Hand Cocktail Kiosk — Client Guide

This guide explains how to download, install, and manage the cocktail kiosk.

## 1. Download the project

1. Open the GitHub project page.
2. Select the green **Code** button.
3. Select **Download ZIP**.
4. Extract the ZIP file.

Advanced users can clone it instead:

```bash
git clone https://github.com/waleed1914/right-hand-cocktail-kiosk.git
cd right-hand-cocktail-kiosk
```

## 2. Test it on a computer

Install Python 3.11 or newer, open a terminal inside the project folder, and run:

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000` in a browser.

The admin panel is at `http://localhost:5000/admin`. The starter PIN is `2468`.

## 3. Install it on Raspberry Pi

Use Raspberry Pi OS Desktop 64-bit. Copy the extracted project folder to:

```text
/home/pi/cocktail-kiosk
```

Then run:

```bash
cd /home/pi/cocktail-kiosk
sudo apt update
sudo apt install -y python3-venv chromium curl
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
chmod +x scripts/start-browser.sh scripts/start-kiosk.sh
```

Install and start the web application:

```bash
sudo cp cocktail-kiosk.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now cocktail-kiosk.service
```

Check that it is running:

```bash
systemctl status cocktail-kiosk.service
curl http://127.0.0.1:5000/
```

## 4. Start Chromium automatically in kiosk mode

On Raspberry Pi OS Trixie with Labwc, open:

```bash
nano ~/.config/labwc/autostart
```

Add:

```bash
/home/pi/cocktail-kiosk/scripts/start-browser.sh &
```

Save the file and reboot:

```bash
sudo reboot
```

Chromium will open the cocktail menu automatically in full-screen kiosk mode.

## 5. Manage cocktails from a phone

Connect the phone and Raspberry Pi to the same Wi-Fi network. Find the Pi address:

```bash
hostname -I
```

For example, if the address is `192.168.1.21`, open:

```text
http://192.168.1.21:5000/admin
```

Use the admin panel to:

- Add a cocktail
- Upload its menu and detail images
- Enter its name, description, and price
- Edit an existing cocktail
- Delete a cocktail

## 6. Change the admin PIN

Edit the service:

```bash
sudo nano /etc/systemd/system/cocktail-kiosk.service
```

Change:

```text
Environment=COCKTAIL_ADMIN_PIN=2468
```

Then reload and restart:

```bash
sudo systemctl daemon-reload
sudo systemctl restart cocktail-kiosk.service
```

## 7. Update the kiosk later

If the project was cloned with Git:

```bash
cd /home/pi/cocktail-kiosk
git pull
source .venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart cocktail-kiosk.service
pkill chromium
```

Chromium should reopen through the desktop autostart configuration. If it does
not, reboot the Pi.

## Important

- Keep the Raspberry Pi on a trusted local network.
- Do not expose port `5000` directly to the public internet.
- Back up the `instance` and `static/uploads` folders before replacing an
  existing installation; they contain menu data and uploaded images.
