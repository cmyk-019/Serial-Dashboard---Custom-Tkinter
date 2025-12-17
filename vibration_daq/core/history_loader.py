import csv
from collections import defaultdict
from datetime import datetime

class HistoryLoader:
    def __init__(self, filepath):
        self.filepath = filepath

    def load(self):
        """
        return:
        {
          motor_id: {
            "t": [],
            "gx": [], "gy": [], "gz": [],
            "mag": [], "suhu": []
          }
        }
        """
        motors = defaultdict(lambda: {
            "t": [],
            "gx": [], "gy": [], "gz": [],
            "mag": [],
            "suhu": []
        })

        with open(self.filepath, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                mid = int(row["motor_id"])

                t = datetime.fromisoformat(row["timestamp"]).timestamp()

                motors[mid]["t"].append(t)
                motors[mid]["gx"].append(float(row["gx"]))
                motors[mid]["gy"].append(float(row["gy"]))
                motors[mid]["gz"].append(float(row["gz"]))
                motors[mid]["mag"].append(float(row["magnitude"]))
                motors[mid]["suhu"].append(float(row["suhu"]))

        return motors
