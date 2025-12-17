# Buka port | Jalanin thread | parse x,y,z | kirim data ke GUI via callback

import threading
import time
import json
import queue
import serial
import serial.tools.list_ports

class SerialReader:
    def __init__(self, baud=115200, callback=None, queue_maxsize=500):
        """
        callback: function(doc_dict) called in reader thread when new JSON parsed.
        If callback is None, docs are put into self.queue for consumer.
        """
        self.baud = baud
        self.callback = callback
        self.queue = queue.Queue(maxsize=queue_maxsize)
        self._stop_event = threading.Event()
        self._thread = None
        self.ser = None
        self.port = None

    @staticmethod
    def list_ports():
        """Return list of serial port names (['COM3', '/dev/ttyUSB0', ...])"""
        return [p.device for p in serial.tools.list_ports.comports()]

    def start(self, port, baud=None):
        if baud is not None:
            self.baud = baud
        if self._thread and self._thread.is_alive():
            return False, "Already running"
        try:
            self.ser = serial.Serial(port, self.baud, timeout=1)
            self.port = port
        except Exception as e:
            return False, f"Failed to open {port}: {e}"

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._reader_loop, daemon=True)
        self._thread.start()
        return True, "Started"

    def stop(self):
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=1.0)
        try:
            if self.ser and self.ser.is_open:
                self.ser.close()
        except Exception:
            pass
        self.ser = None
        self.port = None

    def _reader_loop(self):
        """Read lines, parse JSON, push to queue or callback. Non-blocking socket read."""
        while not self._stop_event.is_set():
            try:
                raw = self.ser.readline()
                if not raw:
                    continue
                try:
                    line = raw.decode('utf-8', errors='ignore').strip()
                except Exception:
                    continue
                if not line:
                    continue
                # sometimes ESP prints debug text (like timestamps). Try to find json start.
                idx = line.find('{')
                if idx > 0:
                    line = line[idx:]
                try:
                    doc = json.loads(line)
                except Exception as e:
                    # # could log the bad line; ignore and continue
                    # print("bad json:", e, line)
                    continue
                # add timestamp from host for logging/ordering (ESP may send t also)
                doc['_ts'] = time.time()
                if self.callback:
                    try:
                        self.callback(doc)
                    except Exception:
                        # swallow exceptions from callback to keep loop alive
                        pass
                else:
                    # put in queue (non-blocking)
                    try:
                        self.queue.put_nowait(doc)
                    except queue.Full:
                        # drop oldest / or drop current - here we drop current
                        pass
            except Exception:
                # generic safety catch to keep thread alive; small sleep to avoid tight loop
                time.sleep(0.05)
