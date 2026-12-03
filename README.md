# Ping-HR-SIM

**HR-SIM (Heart Rate Simulator)** is a Ubuntu-based Bluetooth Low Energy (BLE) peripheral simulator for demonstrating pilot health-monitoring data.

It generates simulated Heart Rate, SpO₂, HRV, battery, and device-status values and exposes them through BLE GATT services for mobile inspection.

> **Disclaimer:** All physiological values are simulated. This is a software development prototype, not a medical device or certified aviation safety system.

## 1. Features

- Standard Heart Rate Service (180D)
- Pulse Oximeter Service (1822)
- Battery Service (180F)
- Custom Pilot Monitoring Service (RMSSD, SDNN, Device Status)
- BLE GATT Read and Notify support
- Configurable device name and UUID mapping
- Android inspection using nRF Connect for Mobile

## 2. Demo Screenshots

### Jetson / ROCK BLE Simulator

![HR-SIM BLE Simulator](demo/demo01.jpg)

### Android Mobile Connection

![HR-SIM Mobile BLE Connection](demo/demo02.jpg)

The Android phone connects to the Ubuntu BLE peripheral using nRF Connect for Mobile to discover services and inspect simulated data.

## HR-SIM – BLE Health Monitoring Demo

![HR-SIM Web](demo/demo03.jfif)

A BLE-based health monitoring featuring:
- Heart Rate
- SpO₂ Simulation
- HRV (RMSSD / SDNN)
- Battery Monitoring
- BLE Connectivity

### Future Development
- Enhanced Web GUI
- Real-time monitoring dashboard
- Sensor data integration

## 3. System Requirements

- NVIDIA Jetson or ROCK 5B+ running Ubuntu (22.04 target environment)
- BLE adapter supporting peripheral / advertising mode
- BlueZ Bluetooth stack
- Python 3
- Ubuntu packages: `python3-dbus`, `python3-gi`, `gir1.2-glib-2.0`
- Android phone with Bluetooth and nRF Connect for Mobile

## 4. Project Structure

```text
HR-SIM/
├── README.md
├── .gitignore
├── config.py
├── main.py
├── simulator.py
├── requirements.txt
├── install.sh
├── run.sh
├── gatt/
│   ├── application.py
│   ├── service.py
│   ├── characteristic.py
│   └── advertisement.py
├── utils/
│   └── uuid_names.py
└── demo/
    ├── demo01.png
    └── demo02.png
```

## 5. Installation & Usage

```bash
cd HR-SIM
chmod +x install.sh run.sh
./install.sh
```

Check the Bluetooth adapter:

```bash
bluetoothctl list
bluetoothctl show
```

Start the simulator:

```bash
./run.sh
```

Alternatively:

```bash
python3 main.py
```

Stop with `Ctrl + C`.

**Note:** The project uses Ubuntu system Python packages for D-Bus and GLib. Run it with a Python environment that can import `dbus` and `gi`; a standard isolated virtual environment may not have access to these modules.

The default Bluetooth adapter is `hci0`. Change `ADAPTER_NAME` in `config.py` if necessary.

## 6. Mobile Connection

1. Start HR-SIM on Ubuntu using `./run.sh`.
2. Enable Bluetooth on the Android phone.
3. Open nRF Connect for Mobile.
4. Grant the requested Bluetooth / Nearby Devices permissions.
5. Scan for the device named `HR-SIM`.
6. Connect and discover the GATT services.
7. Use Read to retrieve values or Notify to receive updates.

Keep the simulator running while connected.

### Simulated Data

| Characteristic | Example Value |
|---|---|
| Heart Rate | 72–77 BPM |
| SpO₂ | 96–99% |
| Battery | 80–85% |
| HRV RMSSD | 35–48 ms |
| HRV SDNN | 45–65 ms |
| Device Status | UTF-8 status text |

Values are generated samples and are not actual human measurements.

## 7. BLE Services & UUIDs

| Service | UUID |
|---|---|
| Heart Rate | `180D` |
| Pulse Oximeter | `1822` |
| Battery | `180F` |
| Pilot Monitoring | `12345678-1234-5678-1234-56789abcdef0` |

### Custom Characteristics

| Characteristic | UUID |
|---|---|
| HRV RMSSD | `12345678-1234-5678-1234-56789abcdef1` |
| HRV SDNN | `12345678-1234-5678-1234-56789abcdef2` |
| Device Status | `12345678-1234-5678-1234-56789abcdef3` |

**Data formats:**

- Heart Rate: 2-byte measurement
- SpO₂: Bluetooth SFLOAT format
- Battery: 1-byte percentage
- RMSSD / SDNN: Unsigned 16-bit little-endian
- Device Status: UTF-8 text

**Custom UUID note:** These are project-defined UUIDs, not Bluetooth SIG-assigned UUIDs. nRF Connect may display them as `Unknown Service` or `Unknown Characteristic`. This is normal.

The `utils/uuid_names.py` mapping provides friendly names in Ubuntu terminal logs. A dedicated mobile application is required to display these custom names automatically on the phone.

## 8. Configuration

Edit `config.py` to change the advertised device name:

```python
LOCAL_NAME = "HR-SIM"
```

Restart the simulator after changing the configuration.

## 9. Safety & Limitations

- All physiological data is simulated.
- No actual heart-rate or SpO₂ sensors are connected.
- HRV values are demonstration data, not calculated from real ECG or PPG signals.
- Battery level is simulated.
- Not intended for medical diagnosis, treatment, flight decisions, or real pilot safety monitoring.
- Not certified as a medical device or aviation safety system.

## 10. Copyright & License

Copyright © 2026 HR-SIM Project. All rights reserved.

This project and its original source code are provided for personal learning, research, and development evaluation.

Redistribution, publication, commercial use, sublicensing, or distribution of modified versions requires prior written permission from the copyright owner.

Third-party components, including BlueZ, D-Bus, Python, and PyGObject, remain subject to their respective licenses.

For permission requests or commercial licensing inquiries, please contact the project copyright owner.

---

**Project:** Ping-HR-SIM  
**Platform:** ROCK 5B+ / NVIDIA Jetson Ubuntu  
**Purpose:** BLE-based simulated pilot health-monitoring demonstrator
