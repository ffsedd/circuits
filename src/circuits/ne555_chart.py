from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# NE555 astable parameters
R1 = 10_000     # Ω
R2 = 100_000    # Ω
C = 10e-6       # F
Vcc = 5.0       # V

# Time constants
tau_charge = (R1 + R2) * C
tau_discharge = R2 * C

# Thresholds
V_trig = Vcc / 3
V_thr = 2 * Vcc / 3

# Compute high/low times analytically
t_high = tau_charge * np.log((Vcc - V_trig)/(Vcc - V_thr))
t_low = tau_discharge * np.log(V_thr / V_trig)
period = t_high + t_low

# Simulation
dt = period / 500
t_total = 2 * period  # simulate 2 periods
t = np.arange(0, t_total, dt)

# Precompute voltage waveform
Vc = np.zeros_like(t)
out = np.zeros_like(t)
charging = True
t0 = 0
v = V_trig

for i, ti in enumerate(t):
    if charging:
        # Analytical charge formula: Vc = Vcc - (Vcc - V0) * exp(-(t-t0)/tau)
        v = Vcc - (Vcc - v) * np.exp(-(ti - t0)/tau_charge)
        if v >= V_thr:
            charging = False
            t0 = ti
    else:
        # Analytical discharge: Vc = V0 * exp(-(t-t0)/tau)
        v = v * np.exp(-(ti - t0)/tau_discharge)
        if v <= V_trig:
            charging = True
            t0 = ti
    Vc[i] = v
    out[i] = Vcc if charging else 0

# Plot setup
fig, ax = plt.subplots(figsize=(8, 4))
ax.set_xlim(0, t_total)
ax.set_ylim(-0.5, Vcc + 0.5)
ax.set_xlabel("Time (s)")
ax.set_ylabel("Voltage (V)")
ax.set_title("NE555 Astable Capacitor Voltage Animation")

# Static lines
ax.axhline(V_thr, color="green", linestyle="--", label="Threshold (2/3 Vcc)")
ax.axhline(V_trig, color="orange", linestyle="--", label="Trigger (1/3 Vcc)")
ax.legend()

# Dynamic lines
line_vc, = ax.plot([], [], color="blue", lw=2, label="Vc")
dot_vc, = ax.plot([], [], 'ro', label="Current Vc")
line_out, = ax.plot([], [], color="red", lw=1, label="Output")

def init():
    line_vc.set_data([], [])
    dot_vc.set_data([], [])
    line_out.set_data([], [])
    return line_vc, dot_vc, line_out

def update(frame):
    line_vc.set_data(t[:frame], Vc[:frame])
    dot_vc.set_data([t[frame]], [Vc[frame]])  # <-- wrap in lists
    line_out.set_data(t[:frame], out[:frame])
    return line_vc, dot_vc, line_out
ani = FuncAnimation(fig, update, frames=len(t), init_func=init, blit=True, interval=10)
plt.show()