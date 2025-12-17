import customtkinter as ctk
from core.history_analysis import HistoryAnalyzer

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

from core.iso_checker import ISOChecker


class HistoryPlot(ctk.CTkFrame):
    METRICS = {
    "rms": "RMS",
    "peak": "PEAK",
    "crest_factor": "CREST FACTOR",
    "mean_suhu": "MEAN SUHU",
    "dominant_freq": "DOMINANT FREQ",
    "dominant_amp": "DOMINANT AMP",
    "band_energy_10_100": "BAND ENERGY 10-100"
    }

    def __init__(self, parent, data):
        super().__init__(parent)

        self.data = data
        self.analyzer = HistoryAnalyzer(fs=100)

        # =====================
        # TOP CONTROL
        # =====================
        self.motor_var = ctk.StringVar(value=str(list(data.keys())[0]))

        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(top, text="Motor").pack(side="top")

        self.motor_menu = ctk.CTkOptionMenu(
            top,
            values=[str(k) for k in data.keys()],
            variable=self.motor_var,
            command=self.update_analysis
        )
        self.motor_menu.pack(side="top", padx=10)

        # =====================
        # METRICS FRAME (card horizontal, centered)
        # =====================
        self.metric_frame = ctk.CTkFrame(self)
        self.metric_frame.pack(fill="x", pady=(0,8))

        self.metric_labels = {}  # dictionary simpan label tiap metric

        for i, (key, display_name) in enumerate(self.METRICS.items()):
            card = ctk.CTkFrame(self.metric_frame, width=120, height=60, corner_radius=10)
            card.grid(row=0, column=i, padx=5, pady=5)
            
            # supaya horizontal selalu di tengah, pakai grid + center alignment
            self.metric_frame.grid_columnconfigure(i, weight=1)
            
            label = ctk.CTkLabel(card, text=f"{display_name}\n0.000", font=("Arial", 15), justify="center")
            label.pack(expand=True)
            
            self.metric_labels[key] = label

        # =====================
        # MATPLOTLIB CANVAS
        # =====================
        self.fig = Figure(figsize=(8, 5), dpi=100, facecolor="#2B2B2B")
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        # =====================
        # ISO CHECKER
        # =====================
        self.iso = ISOChecker()
        self.iso_label = ctk.CTkLabel(
            self,
            text="ISO Status: -",
            font=("Arial", 16, "bold")
        )
        self.iso_label.pack(pady=(0, 8))

        # initial plot
        self.update_analysis(self.motor_var.get())

    # =====================
    # UPDATE ANALYSIS + PLOT
    # =====================
    def update_analysis(self, motor_id):
        mid = int(motor_id)
        motor = self.data[mid]

        # ----- STATISTIK -----
        result = self.analyzer.analyze_motor(motor)

        for k, v in result.items():
            if k in self.metric_labels:
                display_name = self.METRICS[k]
                self.metric_labels[k].configure(text=f"{display_name}\n{v:.4f}")

                # kalau metric RMS, warnai sesuai ISO
                if k == "rms":
                    zone, status, color = self.iso.evaluate(v)
                    self.metric_labels[k].configure(text_color=color)

        # ----- PLOT -----
        self.ax.clear()

        t = np.array(motor["t"])
        mag = np.array(motor["mag"])
        rms = result["rms"]

        # normalisasi waktu biar enak dilihat
        t = t - t[0]

        self.ax.plot(t, mag, label=f"Motor {mid}")
        zone, status, color = self.iso.evaluate(rms)

        self.iso_label.configure(
            text=f"ISO Zone {zone} — {status}",
            text_color=color
        )
        self.ax.set_facecolor("#2B2B2B")  
        self.ax.tick_params(colors="#FFFFFF")
        self.ax.spines['bottom'].set_color("#2B2B2B")
        self.ax.spines['top'].set_color("#2B2B2B")
        self.ax.spines['left'].set_color("#2B2B2B")
        self.ax.spines['right'].set_color("#2B2B2B")
        self.ax.grid(True, color="#FFFFFF", alpha=0.3)
        self.ax.plot([], [], color="#00FFFF")
        self.ax.set_xlabel("Time (s)", color="white")
        self.ax.set_ylabel("Magnitude", color="white")
        self.ax.grid(True)
        self.ax.legend()

        self.canvas.draw()
