import numpy as np

class OfflineSignalProcessor:
    def __init__(self, fs):
        self.fs = fs  # sampling frequency (Hz)

    # ======================
    # STATISTIK
    # ======================
    def rms(self, x):
        x = np.asarray(x)
        return np.sqrt(np.mean(x ** 2))

    def peak(self, x):
        x = np.asarray(x)
        return np.max(np.abs(x))

    def crest_factor(self, x):
        rms = self.rms(x)
        if rms == 0:
            return 0
        return self.peak(x) / rms

    def mean(self, x):
        return np.mean(x)

    # ======================
    # DOMAIN WAKTU
    # ======================
    def moving_average(self, x, window):
        x = np.asarray(x)
        return np.convolve(x, np.ones(window) / window, mode="valid")

    # ======================
    # DOMAIN FREKUENSI
    # ======================
    def fft(self, x):
        x = np.asarray(x)
        n = len(x)

        fft_vals = np.abs(np.fft.rfft(x))
        freqs = np.fft.rfftfreq(n, d=1/self.fs)

        return freqs, fft_vals

    def dominant_frequency(self, x):
        freqs, fft_vals = self.fft(x)
        idx = np.argmax(fft_vals[1:]) + 1  # skip DC
        return freqs[idx], fft_vals[idx]

    def band_energy(self, x, f_low, f_high):
        freqs, fft_vals = self.fft(x)
        mask = (freqs >= f_low) & (freqs <= f_high)
        return np.sum(fft_vals[mask] ** 2)
