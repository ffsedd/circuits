from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Astable555:
    r1: float  # ohms
    r2: float  # ohms
    c: float   # farads

    def frequency(self) -> float:
        """Oscillation frequency (Hz)."""
        return 1.44 / ((self.r1 + 2 * self.r2) * self.c)

    def period(self) -> float:
        """Signal period (s)."""
        return 1 / self.frequency()

    def duty_cycle(self) -> float:
        """Duty cycle (0–1)."""
        return (self.r1 + self.r2) / (self.r1 + 2 * self.r2)

    def t_high(self) -> float:
        """High time (s)."""
        return 0.693 * (self.r1 + self.r2) * self.c

    def t_low(self) -> float:
        """Low time (s)."""
        return 0.693 * self.r2 * self.c


@dataclass(frozen=True, slots=True)
class Monostable555:
    r: float  # ohms
    c: float  # farads

    def pulse_width(self) -> float:
        """Output pulse width (s)."""
        return 1.1 * self.r * self.c


if __name__ == "__main__":
    # Example: astable oscillator
    astable = Astable555(r1=10_000, r2=100_000, c=10e-6)

    print("Astable mode")
    print(f"Frequency: {astable.frequency():.2f} Hz")
    print(f"Period: {astable.period():.3f} s")
    print(f"Duty cycle: {astable.duty_cycle()*100:.1f} %")
    print(f"T_high: {astable.t_high():.3f} s")
    print(f"T_low: {astable.t_low():.3f} s")

    # Example: monostable
    mono = Monostable555(r=100_000, c=10e-6)
    print("\nMonostable mode")
    print(f"Pulse width: {mono.pulse_width():.3f} s")
