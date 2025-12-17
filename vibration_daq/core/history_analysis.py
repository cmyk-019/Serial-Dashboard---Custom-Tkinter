from core.offline_processing import OfflineSignalProcessor

class HistoryAnalyzer:
    def __init__(self, fs):
        self.proc = OfflineSignalProcessor(fs)

    def analyze_motor(self, motor_data):
        mag = motor_data["mag"]
        suhu = motor_data["suhu"]

        result = {
            "rms": self.proc.rms(mag),
            "peak": self.proc.peak(mag),
            "crest_factor": self.proc.crest_factor(mag),
            "mean_suhu": self.proc.mean(suhu),
        }

        dom_f, dom_amp = self.proc.dominant_frequency(mag)
        result["dominant_freq"] = dom_f
        result["dominant_amp"] = dom_amp

        result["band_energy_10_100"] = self.proc.band_energy(
            mag, 50, 500
        )

        return result
