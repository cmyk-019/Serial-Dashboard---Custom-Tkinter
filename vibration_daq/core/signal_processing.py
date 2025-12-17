#  Hitung magnitude | smoothing | moving average | FFT
# Terima data JSON dari serial_reader | auto detect jmlh motor

import math
import queue
import threading
import numpy as np
from collections import deque

class SignalProcessor:
    def __init__(self, output_callback=None, ma_window=5, do_fft=False):
        """
        output_callback(processed_dict)
        kalau None → hasil disimpan di output_queue
        ma_window int, jumlah sampel untuk mov avg
        do_fft bool, hitung FFT magnitude
        """
        self.output_callback = output_callback
        self.output_queue = queue.Queue(maxsize=500)
        self.ma_window = ma_window
        self.do_fft = do_fft
        self.mag_history = {}

    def process(self, doc: dict):
        """
        doc: dict hasil json dari serial_reader
        """
        try:
            suhu_list = doc["suhu"]
            getar_list = doc["getar"]
            ts = doc.get("_ts", None)
        except KeyError:
            return  # format tidak sesuai, drop

        n_motor = min(len(suhu_list), len(getar_list))

        result = {
            "ts": ts,
            "motors": []
        }

        for i in range(n_motor):
            g = getar_list[i]
            gx, gy, gz = g["x"], g["y"], g["z"]
            mag = math.sqrt(gx*gx + gy*gy + gz*gz)

            #  simpan history utk mov avg
            if i not in self.mag_history:
                self.mag_history[i] = deque(maxlen=self.ma_window)
            self.mag_history[i].append(mag)
            mag_ma = np.mean(self.mag_history[i])

            #  FFT
            fft_vals = None
            if self.do_fft and len(self.mag_history[i]) >= 2:
                fft_vals = np.fft.fft(list(self.mag_history[i]))
                fft_vals = np.abs(fft_vals).tolist()

            motor_data = {
                "id": i,
                "suhu": suhu_list[i],
                "gx": gx,
                "gy": gy,
                "gz": gz,
                "mag": mag,
                "mag_ma": mag_ma,
                "fft": fft_vals
            }

            result["motors"].append(motor_data)

        if self.output_callback:
            self.output_callback(result)
        else:
            try:
                self.output_queue.put_nowait(result)
            except queue.Full:
                pass
