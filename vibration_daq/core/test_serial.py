# import serial
# import json
# import time

# PORT = "COM3"
# BAUD = 115200

# ser = serial.Serial(PORT, BAUD, timeout=1)
# print("Connected to", PORT)

# while True:
#     try:
#         line = ser.readline().decode(errors="ignore").strip()
#         if not line or not line.startswith("{"):
#             continue

#         doc = json.loads(line)
#         doc["_ts"] = time.time()

#         print(doc)

#     except Exception as e:
#         print("ERROR:", e)
