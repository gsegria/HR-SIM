#!/usr/bin/env python3
"""Ping-HR-SIM: BLE pilot health data simulator for Jetson Ubuntu."""
import signal
import sys
import dbus
import dbus.mainloop.glib
from gi.repository import GLib

from config import ADAPTER_NAME, ADAPTER_PATH, LOCAL_NAME, APP_PATH, ADVERTISEMENT_PATH
from simulator import PilotSimulator
from gatt.application import GattApplication
from gatt.advertisement import Advertisement

BLUEZ = "org.bluez"


def main():
    dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
    bus = dbus.SystemBus()
    loop = GLib.MainLoop()

    try:
        bus.get_object(BLUEZ, ADAPTER_PATH)
    except dbus.DBusException as exc:
        print(f"[ERROR] Bluetooth adapter {ADAPTER_NAME} unavailable: {exc}")
        print("Check: bluetoothctl list  |  bluetoothctl show")
        return 1

    simulator = PilotSimulator()
    application = GattApplication(bus, simulator, APP_PATH)
    advertisement = Advertisement(bus, ADVERTISEMENT_PATH)

    adapter_obj = bus.get_object(BLUEZ, ADAPTER_PATH)
    gatt_manager = dbus.Interface(adapter_obj, "org.bluez.GattManager1")
    adv_manager = dbus.Interface(adapter_obj, "org.bluez.LEAdvertisingManager1")

    def failed(label):
        def handler(error):
            print(f"[ERROR] {label}: {error}", flush=True)
            loop.quit()
        return handler

    gatt_manager.RegisterApplication(
        application.get_path(), {},
        reply_handler=lambda: print("[BLE] GATT application registered", flush=True),
        error_handler=failed("GATT registration failed"))
    adv_manager.RegisterAdvertisement(
        advertisement.get_path(), {},
        reply_handler=lambda: print(f"[BLE] Advertising as {LOCAL_NAME}", flush=True),
        error_handler=failed("Advertisement registration failed"))

    def tick():
        simulator.tick()
        application.update_notifications()
        return True

    GLib.timeout_add_seconds(1, tick)

    def shutdown(signum=None, frame=None):
        print("\\n[BLE] Stopping...", flush=True)
        try:
            adv_manager.UnregisterAdvertisement(advertisement.get_path())
        except Exception:
            pass
        try:
            gatt_manager.UnregisterApplication(application.get_path())
        except Exception:
            pass
        loop.quit()

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    print("=" * 56)
    print(" Ping-HR-SIM | Simulated Pilot Health BLE Device")
    print(f" Adapter: {ADAPTER_NAME} | BLE name: {LOCAL_NAME}")
    print(" Data source: SIMULATED (not medical measurements)")
    print("=" * 56)
    try:
        loop.run()
    except KeyboardInterrupt:
        shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
