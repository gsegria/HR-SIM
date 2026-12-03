# Ping-HR-SIM

**HR-SIM** is a Ubuntu Bluetooth Low Energy (BLE) peripheral simulator for demonstrating pilot health-monitoring data.

**HR-SIM** means **Heart Rate Simulator**. The project generates sample Heart Rate, SpO₂, HRV, battery, and device-status values, then exposes them through BLE GATT services so a phone can connect and inspect the data.

> **Important:** All physiological values in this project are simulated. This is a software development prototype, not a medical device, certified aviation system, or real pilot-monitoring instrument.

## 1. Features

- Heart Rate Service (180D / 2A37)
- Pulse Oximeter Service (1822 / 2A5F)
- Battery Service (180F / 2A19)
- Custom Pilot Monitoring Service (RMSSD, SDNN, Device Status)
- GATT Read and Notify support
- Friendly UUID names in terminal logs
- Device name and UUIDs configured centrally in `config.py`
- Android phone inspection using **nRF Connect for Mobile**

## 2. Project layout

```text
HR-SIM/
├── main.py
├── config.py
├── simulator.py
├── gatt/
│   ├── __init__.py
│   ├── application.py
│   ├── service.py
│   ├── characteristic.py
│   └── advertisement.py
├── utils/
│   ├── __init__.py
│   └── uuid_names.py
├── requirements.txt
├── install.sh
├── run.sh
└── README.md
```

## 3. Requirements

- NVIDIA Jetson or ROCK5B+ running Ubuntu (Ubuntu 22.04 is the target environment)
- Bluetooth adapter supporting BLE peripheral / advertising mode
- BlueZ Bluetooth stack
- Python 3
- Ubuntu packages: `python3-dbus`, `python3-gi`, `gir1.2-glib-2.0`
- Android phone with Bluetooth enabled
- **nRF Connect for Mobile** installed on the phone

## 4. Install 

Copy or extract the `HR-SIM` project directory onto Ubuntu, then run:

```bash
cd HR-SIM
chmod +x install.sh run.sh
./install.sh
```

The installation script uses Ubuntu's system Python packages. The project is designed to run with the system Python that can import `dbus` and `gi`. Do not run it from a separate virtual environment unless that environment can access those system modules.

Check that the Bluetooth adapter is available:

```bash
bluetoothctl list
bluetoothctl show
```

The default adapter is `hci0`. If your adapter has a different name, change `ADAPTER_NAME` in `config.py`.

## 5. Start and stop the BLE simulator

Start:

```bash
cd HR-SIM
./run.sh
```

Or:

```bash
python3 main.py
```

When startup succeeds, the Ubuntu terminal should report that the GATT application is registered and advertising has started.

Stop the program with:

```text
Ctrl + C
```

Keep the program running while connecting from the phone.

## 6. How to connect and view data on an Android phone

This project can be inspected with **nRF Connect for Mobile**. The phone is the BLE central / GATT client; Ubuntu is the BLE peripheral / GATT server.

### Step 1 — Prepare Ubuntu

1. Turn on Bluetooth on Ubuntu.
2. Start the simulator with `./run.sh`.
3. Keep the terminal open.
4. Confirm that the terminal shows an advertising message for `HR-SIM`.

### Step 2 — Scan from the phone

1. Turn on Bluetooth on the Android phone.
2. Open **nRF Connect for Mobile**.
3. Grant the app the Bluetooth / Nearby Devices permission requested by Android. On some Android versions, location permission may also be requested for BLE scanning.
4. Open the **Scanner** screen and start scanning.
5. Find **HR-SIM** in the device list.
6. Tap **Connect**.

If the device does not appear:
- Confirm the Ubuntu program is still running.
- Move the phone closer to Ubuntu.
- Stop and restart scanning.
- Check that the Ubuntu Bluetooth adapter is not blocked:

```bash
rfkill list
bluetoothctl show
```

### Step 3 — Discover the GATT services

After connecting, use the phone app's service discovery / refresh function if the services are not shown automatically.

The phone should show these services:

| Service | UUID short form | What it contains |
|---|---|---|
| Heart Rate | `180D` | Heart-rate measurement |
| Pulse Oximeter | `1822` | SpO₂ and pulse-rate measurement |
| Battery | `180F` | Battery level |
| Pilot Monitoring (custom) | `...def0` | RMSSD, SDNN, device status |

Tap a service to expand it and view its characteristics.

### Step 4 — Read a value or enable notifications

For each characteristic:

- **Read:** Tap the characteristic's read control (often a downward arrow / read icon) to request its current value.
- **Notify:** Tap the notification control (often an upward arrow / notification icon) to subscribe to updates. If the app asks for confirmation, accept it.
- When notifications are enabled, the value should update as the Ubuntu simulator generates new samples.
- Tap the notification control again to stop notifications.

The exact icons and layout can differ slightly between nRF Connect versions.

### Step 5 — Understand the displayed values

| Phone display / characteristic | Expected content | Notes |
|---|---|---|
| Heart Rate Measurement (`2A37`) | Around 72–77 BPM | Standard 2-byte measurement in this prototype |
| PLX Continuous Measurement (`2A5F`) | SpO₂ around 96–99% and pulse rate | Uses the Bluetooth SFLOAT field format |
| Battery Level (`2A19`) | Around 80–85% | One-byte percentage value |
| HRV RMSSD (`...def1`) | Around 35–48 ms | Custom unsigned 16-bit little-endian value |
| HRV SDNN (`...def2`) | Around 45–65 ms | Custom unsigned 16-bit little-endian value |
| Device Status (`...def3`) | UTF-8 status text | Includes `STATE`, `SOURCE`, HR, SpO₂, HRV, and battery fields |

The values are generated sample data and change over time. They are not readings from a person.

### Step 6 — If nRF Connect shows “Unknown Service”

This is expected for the custom Pilot Monitoring service and its custom characteristics.

The project uses these custom UUIDs:

| Item | Full UUID | Friendly label used by this project |
|---|---|---|
| Pilot Monitoring Service | `12345678-1234-5678-1234-56789abcdef0` | Pilot Monitoring Service |
| RMSSD | `12345678-1234-5678-1234-56789abcdef1` | HRV RMSSD |
| SDNN | `12345678-1234-5678-1234-56789abcdef2` | HRV SDNN |
| Device Status | `12345678-1234-5678-1234-56789abcdef3` | Device Status |

These are project-defined 128-bit UUIDs, not Bluetooth SIG-assigned UUIDs. nRF Connect may therefore label them **Unknown Service** or **Unknown Characteristic**. This does not by itself mean that the BLE service failed.

`utils/uuid_names.py` provides friendly names for Ubuntu terminal logs only. A BLE GATT server cannot force a third-party phone app to display arbitrary service or characteristic names. To show these labels automatically on a phone, use an app that includes this project's UUID-to-name mapping (for example, a dedicated HR-SIM Android app).

## 7. Data format reference

| Characteristic | Data format |
|---|---|
| Heart Rate Measurement | 2 bytes: flags, BPM |
| PLX Continuous Measurement | flags + SpO₂ SFLOAT + pulse-rate SFLOAT |
| Battery Level | One byte, percentage |
| HRV RMSSD | Unsigned 16-bit little-endian, milliseconds |
| HRV SDNN | Unsigned 16-bit little-endian, milliseconds |
| Device Status | UTF-8 encoded text |

## 8. Change the advertised device name

Edit `config.py`:

```python
LOCAL_NAME = "HR-SIM"
```

Restart the program after changing the name.

The advertised BLE local name and the Bluetooth controller's system alias are separate settings. If you also want to change the controller alias, run:

```bash
bluetoothctl
```

Then, at the `bluetoothctl` prompt:

```text
system-alias HR-SIM
show
```

## 9. Troubleshooting

### Phone cannot find HR-SIM

- Confirm `./run.sh` is still running.
- Check `bluetoothctl show` and confirm the adapter is powered on.
- Check `rfkill list` and unblock Bluetooth if necessary.
- Confirm the adapter supports BLE advertising.
- Restart the simulator and scan again.

### Phone connects but no services appear

- Use nRF Connect's refresh / service discovery function.
- Disconnect and reconnect after restarting the Ubuntu program.
- Check the Ubuntu terminal for GATT registration errors.

### Values do not update

- Confirm that notifications have been enabled on the selected characteristic.
- Keep the Ubuntu simulator running.
- Check the Ubuntu terminal for `Notify enabled` messages.

### Python reports missing D-Bus or GLib modules

Install the Ubuntu system packages:

```bash
sudo apt update
sudo apt install -y python3-dbus python3-gi gir1.2-glib-2.0
```

Run the program with the same system Python that can import these modules.

## 10. Safety and limitations

- All physiological values are simulated; no real heart-rate or SpO₂ sensor is connected.
- HRV values are demonstration values, not calculated from a real ECG or PPG signal.
- Battery percentage is simulated and does not represent a physical battery.
- Do not use this software or its values for medical diagnosis, treatment, flight decisions, or real pilot safety monitoring.
- This is a development prototype and is not certified as a medical device or aviation safety system.
- BLE range, connection stability, phone compatibility, and advertising behavior depend on the Ubuntu adapter, BlueZ version, Android version, and phone hardware.

## 11. Copyright and license

Copyright © 2026 HR-SIM Project. All rights reserved.

This project and its original source code are provided for personal learning, research, and development evaluation. Unless the copyright owner gives prior written permission, you may not redistribute, publish, sell, sublicense, or use this project or substantial portions of its source code in a commercial product.

You may modify a local copy for your own testing and development. Any distribution of modified versions remains subject to the copyright owner's permission.

This project may depend on third-party software and system components, including BlueZ, D-Bus, Python, and PyGObject. Those components remain subject to their respective licenses and copyrights. This notice does not replace or override any third-party license.

For permission requests, commercial use, or other licensing questions, contact the project copyright owner.

---

**Project:** HR-SIM  
**Purpose:** BLE simulated pilot health-monitoring data demonstrator  
**Platform:** ROCK5B+ or Jetson Ubuntu
