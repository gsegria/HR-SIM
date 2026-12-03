"""Friendly UUID labels for Jetson console output (not BLE transmitted names)."""
from config import (
    HEART_RATE_SERVICE_UUID, HEART_RATE_MEASUREMENT_UUID,
    PULSE_OXIMETER_SERVICE_UUID, PLX_CONTINUOUS_MEASUREMENT_UUID,
    BATTERY_SERVICE_UUID, BATTERY_LEVEL_UUID,
    PILOT_SERVICE_UUID, HRV_RMSSD_UUID, HRV_SDNN_UUID, DEVICE_STATUS_UUID,
)

UUID_NAMES = {
    HEART_RATE_SERVICE_UUID: "Heart Rate Service",
    HEART_RATE_MEASUREMENT_UUID: "Heart Rate Measurement",
    PULSE_OXIMETER_SERVICE_UUID: "Pulse Oximeter Service",
    PLX_CONTINUOUS_MEASUREMENT_UUID: "SpO2 Continuous Measurement",
    BATTERY_SERVICE_UUID: "Battery Service",
    BATTERY_LEVEL_UUID: "Battery Level",
    PILOT_SERVICE_UUID: "Pilot Monitoring Service",
    HRV_RMSSD_UUID: "HRV RMSSD",
    HRV_SDNN_UUID: "HRV SDNN",
    DEVICE_STATUS_UUID: "Device Status",
}


def get_uuid_name(uuid):
    return UUID_NAMES.get(str(uuid).lower(), "Unknown UUID")
