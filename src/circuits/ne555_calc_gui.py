from __future__ import annotations

import tkinter as tk
from tkinter import ttk


def astable_calc(r1: float, r2: float, c: float) -> tuple[float, float, float, float, float]:
    f = 1.44 / ((r1 + 2 * r2) * c)
    period = 1 / f
    duty = (r1 + r2) / (r1 + 2 * r2)
    t_high = 0.693 * (r1 + r2) * c
    t_low = 0.693 * r2 * c
    return f, period, duty, t_high, t_low


def monostable_calc(r: float, c: float) -> float:
    return 1.1 * r * c


class NE555App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("NE555 Calculator")
        self.geometry("380x320")

        self.mode = tk.StringVar(value="astable")

        top = ttk.Frame(self, padding=10)
        top.pack(fill="both", expand=True)

        ttk.Label(top, text="Mode").grid(row=0, column=0, sticky="w")

        ttk.Radiobutton(top, text="Astable", variable=self.mode, value="astable").grid(row=0, column=1)
        ttk.Radiobutton(top, text="Monostable", variable=self.mode, value="monostable").grid(row=0, column=2)

        ttk.Label(top, text="R1 (Ω)").grid(row=1, column=0, sticky="w")
        self.r1 = ttk.Entry(top)
        self.r1.insert(0, "10000")
        self.r1.grid(row=1, column=1)

        ttk.Label(top, text="R2 (Ω)").grid(row=2, column=0, sticky="w")
        self.r2 = ttk.Entry(top)
        self.r2.insert(0, "100000")
        self.r2.grid(row=2, column=1)

        ttk.Label(top, text="R (Ω)").grid(row=3, column=0, sticky="w")
        self.r = ttk.Entry(top)
        self.r.insert(0, "100000")
        self.r.grid(row=3, column=1)

        ttk.Label(top, text="C (F)").grid(row=4, column=0, sticky="w")
        self.c = ttk.Entry(top)
        self.c.insert(0, "1e-6")
        self.c.grid(row=4, column=1)

        ttk.Button(top, text="Calculate", command=self.calculate).grid(row=5, column=0, columnspan=3, pady=10)

        self.output = tk.Text(top, height=8, width=40)
        self.output.grid(row=6, column=0, columnspan=3)

    def calculate(self) -> None:
        self.output.delete("1.0", tk.END)

        try:
            c = float(self.c.get())

            if self.mode.get() == "astable":
                r1 = float(self.r1.get())
                r2 = float(self.r2.get())

                f, period, duty, t_high, t_low = astable_calc(r1, r2, c)

                self.output.insert(tk.END, f"Frequency: {f:.3f} Hz\n")
                self.output.insert(tk.END, f"Period: {period:.6f} s\n")
                self.output.insert(tk.END, f"Duty cycle: {duty*100:.2f} %\n")
                self.output.insert(tk.END, f"T_high: {t_high:.6f} s\n")
                self.output.insert(tk.END, f"T_low: {t_low:.6f} s\n")

            else:
                r = float(self.r.get())
                pulse = monostable_calc(r, c)

                self.output.insert(tk.END, f"Pulse width: {pulse:.6f} s\n")

        except ValueError:
            self.output.insert(tk.END, "Invalid input values\n")


if __name__ == "__main__":
    app = NE555App()
    app.mainloop()