"""BlueZ ObjectManager and collection of GATT services."""
import dbus
import dbus.service

from config import (
    HEART_RATE_SERVICE_UUID, HEART_RATE_MEASUREMENT_UUID,
    PULSE_OXIMETER_SERVICE_UUID, PLX_CONTINUOUS_MEASUREMENT_UUID,
    BATTERY_SERVICE_UUID, BATTERY_LEVEL_UUID,
    PILOT_SERVICE_UUID, HRV_RMSSD_UUID, HRV_SDNN_UUID, DEVICE_STATUS_UUID,
)
from gatt.service import GattService
from gatt.characteristic import GattCharacteristic


def encode_sfloat(value):
    # IEEE-11073 SFLOAT: 12-bit mantissa, exponent 0 (integer value).
    mantissa = int(value) & 0x0FFF
    return [mantissa & 0xFF, (mantissa >> 8) & 0x0F]


class GattApplication(dbus.service.Object):
    def __init__(self, bus, simulator, path="/"):
        self.path = path
        self.bus = bus
        self.simulator = simulator
        self.services = []
        self.characteristics = []
        super().__init__(bus, self.path)
        self._build()

    def get_path(self):
        return dbus.ObjectPath(self.path)

    def _add_service(self, bus, index, uuid):
        service = GattService(bus, index, uuid)
        self.services.append(service)
        return service

    def _add_char(self, bus, index, uuid, service, provider):
        char = GattCharacteristic(
            bus, index, uuid, service, ["read", "notify"], provider)
        self.characteristics.append(char)
        return char

    def _build(self):
        bus = self.bus

        service = self._add_service(bus, 0, HEART_RATE_SERVICE_UUID)
        self._add_char(bus, 0, HEART_RATE_MEASUREMENT_UUID, service,
                       lambda: [0x00, self.simulator.hr])

        service = self._add_service(bus, 1, PULSE_OXIMETER_SERVICE_UUID)
        self._add_char(bus, 1, PLX_CONTINUOUS_MEASUREMENT_UUID, service,
                       self._spo2_value)

        service = self._add_service(bus, 2, BATTERY_SERVICE_UUID)
        self._add_char(bus, 2, BATTERY_LEVEL_UUID, service,
                       lambda: [self.simulator.battery])

        service = self._add_service(bus, 3, PILOT_SERVICE_UUID)
        self._add_char(bus, 3, HRV_RMSSD_UUID, service,
                       lambda: self._uint16(self.simulator.rmssd))
        self._add_char(bus, 4, HRV_SDNN_UUID, service,
                       lambda: self._uint16(self.simulator.sdnn))
        self._add_char(bus, 5, DEVICE_STATUS_UUID, service,
                       lambda: list(self.simulator.status.encode("utf-8")))

    @staticmethod
    def _uint16(value):
        return [value & 0xFF, (value >> 8) & 0xFF]

    def _spo2_value(self):
        # PLX Continuous Measurement: flags + SpO2 SFLOAT + pulse-rate SFLOAT.
        return [0x00] + encode_sfloat(self.simulator.spo2) + encode_sfloat(
            self.simulator.hr)

    @dbus.service.method("org.freedesktop.DBus.ObjectManager",
                         out_signature="a{oa{sa{sv}}}")
    def GetManagedObjects(self):
        objects = {}
        for service in self.services:
            objects[service.get_path()] = {
                "org.bluez.GattService1":
                    service.GetAll("org.bluez.GattService1")
            }
            for char in service.characteristics:
                objects[char.get_path()] = {
                    "org.bluez.GattCharacteristic1":
                        char.GetAll("org.bluez.GattCharacteristic1")
                }
        return objects

    def update_notifications(self):
        for char in self.characteristics:
            char.update()
