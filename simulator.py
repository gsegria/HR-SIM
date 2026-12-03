"""Deterministic sample-data generator for BLE demonstration."""
import itertools
from config import (
    BATTERY_START_PERCENT, BATTERY_MIN_PERCENT,
    BATTERY_DECREMENT_INTERVAL_SECONDS,
)


class PilotSimulator:
    def __init__(self):
        self._hr = itertools.cycle([72, 74, 75, 77, 76, 74, 73, 75])
        self._spo2 = itertools.cycle([98, 98, 97, 99, 98, 96, 97, 98])
        self._rmssd = itertools.cycle([42, 44, 39, 46, 48, 41, 35, 43])
        self._sdnn = itertools.cycle([55, 58, 52, 61, 65, 54, 45, 57])
        self.hr = next(self._hr)
        self.spo2 = next(self._spo2)
        self.rmssd = next(self._rmssd)
        self.sdnn = next(self._sdnn)
        self.battery = BATTERY_START_PERCENT
        self.elapsed = 0
        self.status = "STATE=READY;SOURCE=SIM"

    def tick(self):
        self.elapsed += 1
        self.hr = next(self._hr)
        self.spo2 = next(self._spo2)
        self.rmssd = next(self._rmssd)
        self.sdnn = next(self._sdnn)
        if self.elapsed % BATTERY_DECREMENT_INTERVAL_SECONDS == 0:
            self.battery -= 1
            if self.battery < BATTERY_MIN_PERCENT:
                self.battery = BATTERY_START_PERCENT
        self.status = (
            f"STATE=READY;SOURCE=SIM;HR={self.hr};SPO2={self.spo2};"
            f"RMSSD={self.rmssd};SDNN={self.sdnn};BAT={self.battery}"
        )
        print(
            f"[SIM] HR={self.hr} bpm | SpO2={self.spo2}% | "
            f"RMSSD={self.rmssd} ms | SDNN={self.sdnn} ms | "
            f"Battery={self.battery}%",
            flush=True,
        )
