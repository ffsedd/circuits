from __future__ import annotations
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk
import tkinter.font as tkFont
from matplotlib.artist import Artist

# --- Standard E-series values ---
E_SERIES = {
    "E6": np.array([1.0, 1.5, 2.2, 3.3, 4.7, 6.8]),
    "E12": np.array([
        1.0,1.2,1.5,1.8,2.2,2.7,3.3,3.9,4.7,5.6,6.8,8.2,
        10,12,15,18,22,27,33,39,47,56,68,82,
        100,120,150,180,220,270,330,390,470,560,680,820,
        1000,1200,1500,1800,2200,2700,3300,3900,4700,5600,6800,8200,
        10000,12000,15000,18000,22000,27000,33000,39000,47000,56000,68000,82000,
        100000,120000,150000,180000,220000,270000,330000,390000,470000,560000,680000,820000,
        1000000
    ]),
    "E24": np.array([1.0,1.1,1.2,1.3,1.5,1.6,1.8,2.0,2.2,2.4,2.7,3.0,3.3,3.6,3.9,4.3,4.7,5.1,5.6,6.2,6.8,7.5,8.2,9.1]),
    "E48": np.array([1.00,1.05,1.10,1.15,1.21,1.27,1.33,1.40,1.47,1.54,1.62,1.69,1.78,1.87,1.96,2.05,
                     2.15,2.26,2.37,2.49,2.61,2.74,2.87,3.01,3.16,3.32,3.48,3.65,3.83,4.02,4.22,4.42,
                     4.64,4.87,5.11,5.36,5.62,5.90,6.19,6.49,6.81,7.15,7.50,7.87,8.25,8.66,9.09,9.53])
}

PERIODS = 50

def nearest_series(value, series):
    idx = np.abs(series - value).argmin()
    return series[idx]

class NE555Simulator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("NE555 Oscillator Simulator")
        self.geometry("1200x700")
        self.Vcc = 5.0
        self.res_series_name = "E12"
        self.cap_series_name = "E12"
        self.snap_var = tk.IntVar(value=1)
        self.active = True

        # Tkinter style
        style = ttk.Style()
        style.configure(".", font=("Roboto", 15))
        self.entry_font = tkFont.Font(family="Roboto", size=15)

        # --- GUI ---
        frame = ttk.Frame(self, padding=10)
        frame.pack(side="top", fill="x")

        # Inputs
        self.entry_r1, self.slider_r1 = self.create_input_slider(frame, "R1 (kΩ):", 0, 1, 100, 10)
        self.entry_r2, self.slider_r2 = self.create_input_slider(frame, "R2 (kΩ):", 1, 1, 100, 100)
        self.entry_c, self.slider_c  = self.create_input_slider(frame, "C (μF):", 2, 0.1, 100, 10)

        # Snap checkbox
        self.snap_check = ttk.Checkbutton(frame, text="Use standard R/C values", variable=self.snap_var,
                                          command=self.on_snap_toggle)
        self.snap_check.grid(row=3, column=2, padx=5, pady=5)

        # Mode selection
        self.mode_var = tk.StringVar(value="Astable")
        ttk.Label(frame, text="Mode:").grid(row=0, column=4)
        mode_menu = ttk.OptionMenu(frame, self.mode_var, "Astable", "Astable", "Monostable", command=lambda e: self.update_plot())
        mode_menu.grid(row=0, column=5, padx=5)

        # E-series selection
        ttk.Label(frame, text="Resistors series:").grid(row=1, column=4)
        series_menu_r = ttk.OptionMenu(frame, tk.StringVar(value=self.res_series_name), self.res_series_name,
                                       *E_SERIES.keys(), command=self.on_series_change)
        series_menu_r.grid(row=1, column=5, padx=5)

        ttk.Label(frame, text="Capacitors series:").grid(row=2, column=4)
        series_menu_c = ttk.OptionMenu(frame, tk.StringVar(value=self.cap_series_name), self.cap_series_name,
                                       *E_SERIES.keys(), command=self.on_series_change)
        series_menu_c.grid(row=2, column=5, padx=5)

        # LED
        self.led_canvas = tk.Canvas(frame, width=30, height=30, bg="black", highlightthickness=0)
        self.led_canvas.grid(row=0, column=6, rowspan=3, padx=10)
        self.led = self.led_canvas.create_oval(2, 2, 28, 28, fill="darkred")

        # Statistics
        self.stats_text = tk.Text(frame, height=6, width=50, font=self.entry_font)
        self.stats_text.grid(row=0, column=7, rowspan=4, padx=10)

        # Matplotlib figure
        self.fig, self.ax = plt.subplots(figsize=(8,4))
        self.t_arr = np.linspace(0, 1, 500)
        self.Vc = np.zeros_like(self.t_arr)
        self.out = np.zeros_like(self.t_arr)

        self.setup_dark_theme()
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(side="top", fill="both", expand=True)

        # Keyboard bindings
        self.bind("<Escape>", lambda e: self.on_close())
        self.bind("<Left>", lambda e: self.adjust_slider(-1))
        self.bind("<Right>", lambda e: self.adjust_slider(1))
        self.bind("<Up>", lambda e: self.adjust_slider(1))
        self.bind("<Down>", lambda e: self.adjust_slider(-1))
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Animation
        self.animation = FuncAnimation(
            self.fig,
            self.animate,
            frames=len(self.t_arr),
            interval=20
        )
        self.update_plot()

    def create_input_slider(self, parent, label, row, from_, to, default):
        ttk.Label(parent, text=label).grid(row=row, column=0)
        entry = ttk.Entry(parent, font=self.entry_font, width=6)
        entry.insert(0, str(default))
        entry.grid(row=row, column=1, padx=5, pady=2)
        slider = tk.Scale(parent, from_=from_, to=to, orient=tk.HORIZONTAL,
                          resolution=(to-from_)/200, length=250)
        slider.set(default)
        slider.grid(row=row, column=2, padx=5, pady=2)
        slider.configure(command=lambda v, e=entry: self.on_slider_move(e, v))
        entry.bind("<Return>", lambda event, s=slider: self.on_entry_change(s, entry))
        return entry, slider

    def on_slider_move(self, entry, value):
        val = float(value)
        if self.snap_var.get():
            series = E_SERIES[self.res_series_name] if entry in [self.entry_r1, self.entry_r2] else E_SERIES[self.cap_series_name]
            val = nearest_series(val, series)
        entry.delete(0, tk.END)
        entry.insert(0, f"{val:.2f}")
        self.update_plot()

    def on_entry_change(self, slider, entry):
        try:
            val = float(entry.get())
            if self.snap_var.get():
                series = E_SERIES[self.res_series_name] if entry in [self.entry_r1, self.entry_r2] else E_SERIES[self.cap_series_name]
                val = nearest_series(val, series)
                entry.delete(0, tk.END)
                entry.insert(0, f"{val:.2f}")
            slider.set(val)
            self.update_plot()
        except ValueError:
            pass

    def on_snap_toggle(self):
        for entry, slider in [(self.entry_r1, self.slider_r1), (self.entry_r2, self.slider_r2), (self.entry_c, self.slider_c)]:
            try:
                val = float(entry.get())
                if self.snap_var.get():
                    series = E_SERIES[self.res_series_name] if entry in [self.entry_r1, self.entry_r2] else E_SERIES[self.cap_series_name]
                    val = nearest_series(val, series)
                    entry.delete(0, tk.END)
                    entry.insert(0, f"{val:.2f}")
                    slider.set(val)
            except ValueError:
                pass
        self.update_plot()

    def on_series_change(self, _=None):
        self.update_plot()

    def adjust_slider(self, delta):
        widget = self.focus_get()
        for entry, slider in [(self.entry_r1, self.slider_r1), (self.entry_r2, self.slider_r2), (self.entry_c, self.slider_c)]:
            if widget == entry or widget == slider:
                val = slider.get() + delta * slider.cget("resolution")
                val = max(slider.cget("from"), min(slider.cget("to"), val))
                slider.set(val)
                break

    def update_plot(self):
        if not self.active:
            return
        try:
            R1 = float(self.entry_r1.get()) * 1e3
            R2 = float(self.entry_r2.get()) * 1e3
            C  = float(self.entry_c.get()) * 1e-6
        except ValueError:
            self.stats_text.delete("1.0", tk.END)
            self.stats_text.insert(tk.END, "Invalid input")
            return

        V_trig = self.Vcc/3
        V_thr = 2*self.Vcc/3
        tau_charge = (R1 + R2)*C
        tau_discharge = R2*C
        t_high = tau_charge * np.log((self.Vcc - V_trig)/(self.Vcc - V_thr))
        t_low = tau_discharge * np.log(V_thr / V_trig)
        period = t_high + t_low
        self.freq = 1/period
        self.duty = t_high/period

        dt = period/PERIODS
        t_total = 2*period
        self.t_arr = np.arange(0, t_total, dt)*1e3
        self.Vc = np.zeros_like(self.t_arr)
        self.out = np.zeros_like(self.t_arr)
        charging = True
        t0 = 0
        v = V_trig
        for i, ti in enumerate(self.t_arr*1e-3):
            if charging:
                v = self.Vcc - (self.Vcc - v) * np.exp(-(ti - t0)/tau_charge)
                if v >= V_thr:
                    charging = False
                    t0 = ti
            else:
                v = v * np.exp(-(ti - t0)/tau_discharge)
                if v <= V_trig:
                    charging = True
                    t0 = ti
            self.Vc[i] = v
            self.out[i] = self.Vcc if charging else 0

        self.ax.set_xlim(0, self.t_arr[-1])
        self.canvas.draw_idle()
        self.update_stats()

    def update_stats(self):
        t_high = self.duty / self.freq
        t_low = (1 - self.duty) / self.freq

        self.stats_text.delete("1.0", tk.END)
        self.stats_text.insert(tk.END, f"Frequency: {self.freq:.2f} Hz\n")
        self.stats_text.insert(tk.END, f"Period: {1/self.freq*1e3:.3f} ms\n")
        self.stats_text.insert(tk.END, f"High time: {t_high*1e3:.3f} ms\n")
        self.stats_text.insert(tk.END, f"Low time: {t_low*1e3:.3f} ms\n")
        self.stats_text.insert(tk.END, f"Duty cycle: {self.duty*100:.2f} %\n")

    def setup_dark_theme(self):
        self.fig.patch.set_facecolor('#1e1e1e')
        self.ax.set_facecolor('#1e1e1e')
        self.ax.tick_params(colors='white', labelcolor='white')
        for spine in self.ax.spines.values():
            spine.set_color('white')
        self.ax.yaxis.label.set_color('white')
        self.ax.xaxis.label.set_color('white')
        self.ax.title.set_color('white')
        self.ax.grid(color='gray', linestyle=':', linewidth=0.5)

        self.line, = self.ax.plot([], [], color="cyan", lw=2, label="Capacitor Vc")
        self.fill = self.ax.fill_between([], [], [], color='red', alpha=0.3, label="Output High")
        self.thr_line = self.ax.axhline(self.Vcc*2/3, color="green", linestyle="--", label="Threshold")
        self.trig_line = self.ax.axhline(self.Vcc/3, color="orange", linestyle="--", label="Trigger")
        self.ax.legend(facecolor='#2e2e2e', edgecolor='white', labelcolor='white')

    def animate(self, frame) -> list[Artist]:
        self.line.set_data(self.t_arr, self.Vc)
        for coll in self.ax.collections:
            coll.remove()
        self.fill = self.ax.fill_between(self.t_arr, 0, self.out, color='red', alpha=0.3)
        self.led_canvas.itemconfig(self.led, fill="red" if self.out[frame % len(self.out)] > 0 else "darkred")
        return [self.line, self.fill, self.thr_line, self.trig_line]

    def on_close(self):
        self.active = False
        if hasattr(self, "animation"):
            self.animation.event_source.stop()  # stop the timer
            del self.animation                  # remove reference
        self.after(100, self.destroy)           # destroy after pending events finish
        print("NE555 Simulator closed")
        sys.exit(0)

if __name__ == "__main__":
    app = NE555Simulator()
    app.mainloop()