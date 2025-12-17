#  buat csv per hari | append tiap sampel | jaminan aman biar ga corrupt
import csv
import os
import threading
from datetime import datetime

class CSVDataLogger:
    def __init__(self, base_dir="data"):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)

        self._lock = threading.Lock()
        self._current_date = None
        self._file = None
        self._writer = None

    def _open_file_if_needed(self):
        today = datetime.now().strftime("%d_%m_%Y")

        if self._current_date != today:
            # tutup file lama
            if self._file:
                self._file.close()

            self._current_date = today
            filename = os.path.join(self.base_dir, f"{today}.csv")

            file_exists = os.path.isfile(filename)
            self._file = open(filename, "a", newline="", encoding="utf-8")
            self._writer = csv.writer(self._file)

            # tulis header kalau file baru
            if not file_exists:
                self._writer.writerow([
                    "timestamp",
                    "motor_id",
                    "gx", "gy", "gz",
                    "magnitude",
                    "magnitude_ma",
                    "suhu"
                ])

    def log(self, processed_data: dict):
        """
        processed_data = output dari SignalProcessor
        """
        with self._lock:
            self._open_file_if_needed()

            ts = processed_data.get("ts", None)
            ts_str = datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S.%f") \
                     if ts else ""

            for m in processed_data["motors"]:
                self._writer.writerow([
                    ts_str,
                    m["id"],
                    f"{m['gx']:.5f}",
                    f"{m['gy']:.5f}",
                    f"{m['gz']:.5f}",
                    f"{m['mag']:.5f}",
                    f"{m['mag_ma']:.5f}",
                    f"{m['suhu']:.2f}"
                ])

            self._file.flush()

    def close(self):
        with self._lock:
            if self._file:
                self._file.close()
                self._file = None
