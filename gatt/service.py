"""BlueZ GATT service object."""
import dbus
import dbus.service


class GattService(dbus.service.Object):
    PATH_BASE = "/org/bluez/example/service"

    def __init__(self, bus, index, uuid, primary=True):
        self.path = f"{self.PATH_BASE}{index}"
        self.uuid = uuid.lower()
        self.primary = primary
        self.characteristics = []
        super().__init__(bus, self.path)

    def get_path(self):
        return dbus.ObjectPath(self.path)

    def add_characteristic(self, characteristic):
        self.characteristics.append(characteristic)

    @dbus.service.method("org.freedesktop.DBus.Properties",
                         in_signature="s", out_signature="a{sv}")
    def GetAll(self, interface):
        if interface != "org.bluez.GattService1":
            raise dbus.exceptions.DBusException(
                "org.freedesktop.DBus.Error.UnknownInterface", interface)
        return {
            "UUID": dbus.String(self.uuid),
            "Primary": dbus.Boolean(self.primary),
            "Characteristics": dbus.Array(
                [c.get_path() for c in self.characteristics], signature="o"),
        }

    @dbus.service.method("org.freedesktop.DBus.Properties",
                         in_signature="ss", out_signature="v")
    def Get(self, interface, prop):
        props = self.GetAll(interface)
        if prop not in props:
            raise dbus.exceptions.DBusException(
                "org.freedesktop.DBus.Error.InvalidArgs", prop)
        return props[prop]
