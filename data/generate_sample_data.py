"""Writes fake IoT data to data/raw/health.csv and data/raw/raw_data.csv.

20 devices, one day. Every 5 minutes each device connects: a `health` row is
written first, then a few seconds later one `raw_data` row per sensor
(pressure, wind, temp, relative_humidity, soil_moisture).

Devices that behave differently, to exercise health_wind_data:

- dev-04  last connection is in health but its readings haven't landed yet  -> should pass
- dev-07  wind sensor dies at 12:00                                         -> should fail
- dev-11  connects every 10 minutes instead of 5, but sends everything      -> should pass
- dev-13  20% of uploads lost: health row written, no readings              -> should fail
- dev-16  3% of uploads lost                                                -> should pass
- dev-20  installed at 22:00; connects but no readings arrive yet           -> should fail
"""

from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).parent / "raw"
SEED = 7
DAY = pd.Timestamp("2026-12-18")
DEVICES = [f"dev-{i:02d}" for i in range(1, 21)]
SENSORS = {
    "pressure": (1013.0, 6.0, -np.inf, np.inf),  # hPa
    "wind": (6.0, 3.0, 0, np.inf),  # m/s
    "temp": (24.0, 5.0, -np.inf, np.inf),  # deg C
    "relative_humidity": (60.0, 12.0, 0, 100),  # %
    "soil_moisture": (30.0, 6.0, 0, 100),  # %
}


def main() -> None:
    rng = np.random.default_rng(SEED)
    health, raw = [], []

    for device in DEVICES:
        every = 10 if device == "dev-11" else 5
        start = DAY + pd.Timedelta(hours=22) if device == "dev-20" else DAY
        slots = pd.date_range(start, DAY + pd.Timedelta(days=1), freq=f"{every}min", inclusive="left")

        for i, slot in enumerate(slots):
            connected_at = slot + pd.Timedelta(seconds=int(rng.integers(0, 20)))
            health.append({"device_id": device, "connected_at": connected_at, "rssi_dbm": int(rng.normal(-70, 6))})

            if device == "dev-20":
                continue
            if device == "dev-04" and i == len(slots) - 1:
                continue
            if device == "dev-13" and rng.random() < 0.20:
                continue
            if device == "dev-16" and rng.random() < 0.03:
                continue

            ts = connected_at + pd.Timedelta(seconds=int(rng.integers(2, 10)))
            for sensor, (mean, sd, lo, hi) in SENSORS.items():
                if device == "dev-07" and sensor == "wind" and slot.hour >= 12:
                    continue
                value = round(float(np.clip(rng.normal(mean, sd), lo, hi)), 2)
                raw.append({"device_id": device, "ts": ts, "sensor": sensor, "value": value})

    RAW.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(health).to_csv(RAW / "health.csv", index=False)
    pd.DataFrame(raw).to_csv(RAW / "raw_data.csv", index=False)
    print(f"wrote {len(health)} health rows and {len(raw)} raw_data rows for {len(DEVICES)} devices to {RAW}")


if __name__ == "__main__":
    main()
