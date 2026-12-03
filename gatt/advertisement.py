"""BlueZ LE peripheral advertisement."""
import dbus
import dbus.service
from config import (
    LOCAL_NAME, HEART_RATE_SERVICE_UUID, PULSE_OXIMETER_SERVICE_UUID,
    BATTERY_SERVICE_UUID, PILOT_SERVICE_UUID, ADVERTISEMENT_PATH,
)


class Advertisement(dbus.service.Object):
    def __init__(self, bus, path=ADVERTISEMENT_PATH):
        self.path = path
        super().__init__(bus, path)

    def get_path(self):
        return dbus.ObjectPath(self.path)

    @dbus.service.method("org.freedesktop.DBus.Properties",
                         in_signature="s", out_signature="a{sv}")
    def GetAll(self, interface):
        if interface != "org.bluez.LEAdvertisement1":
            raise dbus.exceptions.DBusException(
                "org.freedesktop.DBus.Error.UnknownInterface", interface)
        return {
            "Type": dbus.String("peripheral"),
            "LocalName": dbus.String(LOCAL_NAME),
            "ServiceUUIDs": dbus.Array([
                HEART_RATE_SERVICE_UUID,
                PULSE_OXIMETER_SERVICE_UUID,
                BATTERY_SERVICE_UUID,
                PILOT_SERVICE_UUID,
            ], signature="s"),
            "Includes": dbus.Array(["tx-power"], signature="s"),
        }

    @dbus.service.method("org.freedesktop.DBus.Properties",
                         in_signature="ss", out_signature="v")
    def Get(self, interface, prop):
        props = self.GetAll(interface)
        if prop not in props:
            raise dbus.exceptions.DBusException(
                "org.freedesktop.DBus.Error.InvalidArgs", prop)
        return props[prop]

    @dbus.service.method("org.bluez.LEAdvertisement1",
                         in_signature="", out_signature="")
    def Release(self):
        print("[BLE] Advertisement released", flush=True)
