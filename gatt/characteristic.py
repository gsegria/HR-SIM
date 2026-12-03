"""Reusable BlueZ GATT characteristic implementation."""
import dbus
import dbus.service
from utils.uuid_names import get_uuid_name


def as_byte_array(values):
    return dbus.Array([dbus.Byte(int(v) & 0xFF) for v in values], signature="y")


class GattCharacteristic(dbus.service.Object):
    PATH_BASE = "/org/bluez/example/char"

    def __init__(self, bus, index, uuid, service, flags, value_provider):
        self.path = f"{self.PATH_BASE}{index}"
        self.uuid = uuid.lower()
        self.name = get_uuid_name(self.uuid)
        self.service = service
        self.flags = flags
        self.value_provider = value_provider
        self.notifying = False
        self.value = []
        super().__init__(bus, self.path)
        service.add_characteristic(self)

    def get_path(self):
        return dbus.ObjectPath(self.path)

    @dbus.service.method("org.bluez.GattCharacteristic1",
                         in_signature="a{sv}", out_signature="ay")
    def ReadValue(self, options):
        self.value = list(self.value_provider())
        print(f"[BLE] Read {self.name}: {self.value}", flush=True)
        return as_byte_array(self.value)

    @dbus.service.method("org.bluez.GattCharacteristic1",
                         in_signature="", out_signature="")
    def StartNotify(self):
        if not self.notifying:
            self.notifying = True
            self.value = list(self.value_provider())
            print(f"[BLE] Notify enabled: {self.name}", flush=True)
            self.PropertiesChanged(
                "org.bluez.GattCharacteristic1",
                {"Value": as_byte_array(self.value)}, [])

    @dbus.service.method("org.bluez.GattCharacteristic1",
                         in_signature="", out_signature="")
    def StopNotify(self):
        if self.notifying:
            self.notifying = False
            print(f"[BLE] Notify disabled: {self.name}", flush=True)

    def update(self):
        if self.notifying:
            self.value = list(self.value_provider())
            self.PropertiesChanged(
                "org.bluez.GattCharacteristic1",
                {"Value": as_byte_array(self.value)}, [])

    @dbus.service.method("org.freedesktop.DBus.Properties",
                         in_signature="s", out_signature="a{sv}")
    def GetAll(self, interface):
        if interface != "org.bluez.GattCharacteristic1":
            raise dbus.exceptions.DBusException(
                "org.freedesktop.DBus.Error.UnknownInterface", interface)
        return {
            "Service": self.service.get_path(),
            "UUID": dbus.String(self.uuid),
            "Flags": dbus.Array(self.flags, signature="s"),
            "Value": as_byte_array(self.value),
        }

    @dbus.service.method("org.freedesktop.DBus.Properties",
                         in_signature="ss", out_signature="v")
    def Get(self, interface, prop):
        props = self.GetAll(interface)
        if prop not in props:
            raise dbus.exceptions.DBusException(
                "org.freedesktop.DBus.Error.InvalidArgs", prop)
        return props[prop]

    @dbus.service.signal("org.freedesktop.DBus.Properties",
                         signature="sa{sv}as")
    def PropertiesChanged(self, interface, changed, invalidated):
        pass
