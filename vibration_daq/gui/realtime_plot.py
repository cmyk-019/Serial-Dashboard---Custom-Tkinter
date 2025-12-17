from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from collections import deque
import numpy as np
import customtkinter as ctk

class RealtimePlotter:
    def __init__(self, parent_frame, maxlen=50):
        self.parent_frame = parent_frame
        self.maxlen = maxlen
        self.motor_frames = {}  # motor_id -> dict

    def _create_motor_plot(self, mid):
        frame = ctk.CTkFrame(self.parent_frame)
        frame.pack(fill="x", padx=8, pady=8)

        title = ctk.CTkLabel(frame, text=f"Motor {mid}", font=("Arial", 18, "bold"), anchor="center")
        title.pack(fill="x", pady=(8,0))

        # ===== MAGNITUDE FIG =====
        fig = Figure(figsize=(15, 4), dpi=100, facecolor="#2B2B2B")  # bg plot colour
        ax_mag = fig.add_subplot(121)
        ax_mag.set_facecolor("#2B2B2B")          # warna bg grid none
        ax_mag.tick_params(colors="#FFFFFF")
        ax_mag.spines['bottom'].set_color("#2B2B2B")
        ax_mag.spines['top'].set_color("#2B2B2B")
        ax_mag.spines['left'].set_color("#2B2B2B")
        ax_mag.spines['right'].set_color("#2B2B2B")
        ax_mag.set_ylabel("Magnitude", color="white")
        ax_mag.grid(True, color="#FFFFFF", alpha=0.3)


        # ===== SUHU FIG =====
        ax_suhu = fig.add_subplot(122)
        ax_suhu.set_facecolor("#2B2B2B")          # warna bg grid none
        ax_suhu.tick_params(colors="#FFFFFF")
        ax_suhu.spines['bottom'].set_color("#2B2B2B")
        ax_suhu.spines['top'].set_color("#2B2B2B")
        ax_suhu.spines['left'].set_color("#2B2B2B")
        ax_suhu.spines['right'].set_color("#2B2B2B")
        ax_suhu.set_ylabel("Suhu (°C)", color="white")
        ax_suhu.grid(True, color="#FFFFFF", alpha=0.3)

        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.get_tk_widget().pack(fill="x")

        line_mag, = ax_mag.plot([], [], color="#00FFFF")


        line_suhu, = ax_suhu.plot([], [], color="#FFA500")

        self.motor_frames[mid] = {
            "frame": frame,
            "title": title,
            "mag": {
                "ax": ax_mag,
                "line": line_mag,
                "canvas": canvas,
                "hist": deque(maxlen=self.maxlen),
            },
            "suhu": {
                "ax": ax_suhu,
                "line": line_suhu,
                "canvas": canvas,
                "hist": deque(maxlen=self.maxlen),
            }
        }

    def update_plot(self, data):
        for m in data["motors"]:
            mid = m["id"]

            if mid not in self.motor_frames:
                self._create_motor_plot(mid)

            mag = self.motor_frames[mid]["mag"]
            suhu = self.motor_frames[mid]["suhu"]

            mag["hist"].append(m["mag_ma"])
            suhu["hist"].append(m["suhu"])

            x = np.arange(len(mag["hist"]))

            mag["line"].set_data(x, mag["hist"])
            mag["ax"].set_xlim(0, self.maxlen)
            mag["ax"].relim()
            mag["ax"].autoscale_view()
            mag["canvas"].draw_idle()

            suhu["line"].set_data(x, suhu["hist"])
            suhu["ax"].set_xlim(0, self.maxlen)
            suhu["ax"].relim()
            suhu["ax"].autoscale_view()
            suhu["canvas"].draw_idle()

    def set_iso_title(self, motor_id, zone, status, color):
        if motor_id not in self.motor_frames:
            return

        lbl = self.motor_frames[motor_id]["title"]
        lbl.configure(
            text=f"Motor {motor_id} | ISO {zone} — {status}",
            text_color=color
        )