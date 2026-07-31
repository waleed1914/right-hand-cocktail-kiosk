# Client Quick Start — Raspberry Pi

You only need the project folder and a Raspberry Pi connected to the internet.

## Install

1. Download the project ZIP from GitHub and extract it on the Raspberry Pi.
2. Open the extracted folder.
3. Right-click inside the folder and select **Open in Terminal**.
4. Run this single command:

```bash
bash install-on-pi.sh
```

Enter the Raspberry Pi password when requested.

The installer will:

- Install everything the kiosk needs
- Install the cocktail website
- Include all supplied cocktail pictures and menu data
- Start the website automatically
- Configure Chromium to open full-screen after startup
- Reboot the Raspberry Pi

After rebooting, the cocktail menu should open automatically.

## Open the admin panel from a phone

Connect the phone to the same Wi-Fi as the Raspberry Pi.

On the Raspberry Pi, open Terminal and run:

```bash
hostname -I
```

If the first address shown is `192.168.1.21`, open this on the phone:

```text
http://192.168.1.21:5000/admin
```

The initial admin PIN is:

```text
2468
```

The admin panel can add, edit, delete, and upload pictures for cocktails.

## If the menu does not open

Reboot once:

```bash
sudo reboot
```

For additional details, see `CLIENT_DOWNLOAD_AND_SETUP.md`.
