#  tampilan awal -> pilih serial port | tombol connect | tombol start/stop | frame utk grafik | tombol load history
# gui/main_window.py
import customtkinter as ctk
import threading
import time

from core.serial_reader import SerialReader
from core.signal_processing import SignalProcessor
from core.data_logger import CSVDataLogger
from tkinter import filedialog
from core.history_loader import HistoryLoader
# from gui.history_window import HistoryWindow
from core.iso_checker import ISOChecker

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        # init state
        self._connected = False
        self._consumer_thread = None
        self._stop_consumer = threading.Event()

        self.title("Vibration DAQ")
        self.geometry("900x900")

        self.current_view = "realtime"
        self.processor = SignalProcessor(output_callback=self.on_processed_data)
        self.reader = SerialReader(callback=self.on_raw_doc)
        self.logger = CSVDataLogger(base_dir="data")

        # Top frame: port select + buttons
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=12, pady=12)

        self.port_var = ctk.StringVar(value="-- select port --")
        self.port_menu = ctk.CTkOptionMenu(top, values=[], variable=self.port_var)
        self.port_menu.pack(side="left", padx=(0,8))

        self.refresh_btn = ctk.CTkButton(top, text="Refresh", command=self.refresh_ports)
        self.refresh_btn.pack(side="left", padx=(0,8))

        self.connect_btn = ctk.CTkButton(top, text="Connect", command=self.toggle_connect)
        self.connect_btn.pack(side="left", padx=(0,8))

        self.toggle_btn = ctk.CTkButton(top, text="History", command=self.toggle_view)
        self.toggle_btn.pack(side="left", padx=8)

        self.status_label = ctk.CTkLabel(top, text="Status: Disconnected")
        self.status_label.pack(side="left", padx=(12,0))

        self.content = ctk.CTkFrame(self)
        self.content.pack(fill="both", expand=True, padx=12, pady=12)
        
        # realtime view
        self.realtime_view = ctk.CTkFrame(self.content)
        self.realtime_view.pack(fill="both", expand=True)
        
        # log box
        self.log_box = ctk.CTkTextbox(self.realtime_view, height=50)
        self.log_box.pack(fill="x")

        # scrollable plot area
        self.plot_scroll = ctk.CTkScrollableFrame(self.realtime_view)
        self.plot_scroll.pack(fill="both", expand=True)

        # realtime plot
        from gui.realtime_plot import RealtimePlotter
        self.plotter = RealtimePlotter(self.plot_scroll)

        # ISO Checker (REALTIME ONLY)
        self.iso = ISOChecker()
        self.iso_labels = {}

        self.iso_frame = ctk.CTkFrame(self)
        self.iso_frame.pack(fill="x", padx=12, pady=(4,8))

        # initial fill
        self.refresh_ports()
        self.show_realtime()


    def refresh_ports(self):
        ports = SerialReader.list_ports()
        if not ports:
            ports = ["(no ports)"]
        # CTkOptionMenu requires list; set menu
        self.port_menu.configure(values=ports)
        # set default selected if not set
        if ports and self.port_var.get() not in ports:
            self.port_var.set(ports[0])

    def toggle_connect(self):
        if not self._connected:
            port = self.port_var.get()
            if not port or port == "(no ports)":
                self._append_log("No port selected")
                return
            ok, msg = self.reader.start(port)
            if not ok:
                self._append_log(f"Connect failed: {msg}")
                return
            self._append_log(f"Connected to {port}")
            self.status_label.configure(text=f"Status: Connected ({port})")
            self.connect_btn.configure(text="Disconnect")
            self._connected = True
            # consumer thread to drain queue if no callback used; here we used callback
            # start a small thread to periodically refresh ports (in case of hotplug)
            self._stop_consumer.clear()
            self._consumer_thread = threading.Thread(target=self._periodic_refresh, daemon=True)
            self._consumer_thread.start()
        else:
            self.reader.stop()
            self._append_log("Disconnected")
            self.status_label.configure(text="Status: Disconnected")
            self.connect_btn.configure(text="Connect")
            self._connected = False
            self._stop_consumer.set()

    def toggle_view(self):
        if self.current_view == "realtime":
            self.show_history()
        else:
            self.show_realtime()

    def show_realtime(self):
        self.show_view(self.realtime_view)
        self.toggle_btn.configure(text="History")
        self.current_view = "realtime"

        self.iso_frame.pack(fill="x", padx=12, pady=(4,8))

    def show_history(self):
        file_path = filedialog.askopenfilename(
            title="Select history CSV",
            initialdir="data",
            filetypes=[("CSV files", "*.csv")]
        )
        if not file_path:
            return

        data = HistoryLoader(file_path).load()

        if hasattr(self, "history_view") and self.history_view:
            self.history_view.destroy()

        from gui.history_plot import HistoryPlot
        self.history_view = HistoryPlot(self.content, data)

        self.show_view(self.history_view)
        self.iso_frame.pack_forget()

        self.toggle_btn.configure(text="Realtime")
        self.current_view = "history"

    def load_history(self):
        file_path = filedialog.askopenfilename(
            title="Select history CSV",
            initialdir="data",
            filetypes=[("CSV files", "*.csv")]
        )
        if not file_path:
            return

        data = HistoryLoader(file_path).load()

        # hapus history lama kalau ada
        if hasattr(self, "history_view") and self.history_view:
            self.history_view.destroy()

        from gui.history_plot import HistoryPlot
        self.history_view = HistoryPlot(self.content, data)

        self.show_view(self.history_view)


    def show_view(self, view):
        for w in self.content.winfo_children():
            w.pack_forget()
        view.pack(fill="both", expand=True)

    def _periodic_refresh(self):
        # refresh ports every 3s so UI responds to device plug/unplug
        while not self._stop_consumer.is_set():
            time.sleep(3)
            if self.winfo_exists():
                self.after(0, self.refresh_ports)

    def _append_log(self, text):
        self.log_box.insert("end", f"{text}\n")
        self.log_box.see("end")

    # callback from SerialReader when new JSON document arrives
    def on_new_doc(self, doc):
        # This callback is called from reader thread — must schedule UI updates on main thread
        # Use after() to safely append log
        pretty = f"t={doc.get('_ts'):.3f} | {doc}"
        self.after(0, lambda: self._append_log(pretty))

    def on_raw_doc(self, doc):
        # print("Raw:",doc)
        self.after(0, lambda: self.processor.process(doc))

    def on_processed_data(self, data):
        # sementara: print ke log
        # print("processed:", data)
        text = f"[PROC] t={data['ts']:.2f} "
        for m in data["motors"]:
            mid = m["id"]
            rms = m["mag_ma"]  # pakai MA biar stabil

            zone, status, color = self.iso.evaluate(rms)
            
            # buat label kalau belum ada
            if mid not in self.iso_labels:
                lbl = ctk.CTkLabel(
                    self.iso_frame,
                    text="",
                    font=("Arial", 14, "bold")
                )
                lbl.pack(anchor="w")
                self.iso_labels[mid] = lbl

                # update label motor ini
            self.iso_labels[mid].configure(
                text=f"Motor {mid} | ISO {zone} — {status}",
                text_color=color
            )

            # self.plotter.set_iso_title(mid, zone, status, color)

            text += f"| M{m['id']} "
            text += f"mag={m['mag']:.3f} "
            text += f"MA={m['mag_ma']:.3f} "
            if m['fft']:
                text += f"FFT0={m['fft'][0]:.3f} "
            text += f"gx={m['gx']:.3f} gy={m['gy']:.3f} gz={m['gz']:.3f} "
            text += f"suhu={m['suhu']:.1f} "

        # simpan ke CSV
        self.logger.log(data)
        if self.winfo_exists():
            self.after(0, lambda: self.plotter.update_plot(data))

    def on_closing(self):
        try:
            self.logger.close()
        except Exception:
            pass
        self.destroy()

if __name__ == "__main__":
    app = MainWindow()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
