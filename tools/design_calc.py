#!/usr/bin/env python3
"""Design equations for the four-stage op-amp function generator.

Prints the predicted thresholds, frequencies and amplitudes from the component values in
simulation/function_generator.asc, so they can be compared with LTspice and the scope.
    python3 tools/design_calc.py
"""
from math import log, pi

VSAT = 11.0                     # ADTL084 output swing on +/-12 V rails

# Stage 1: Schmitt-trigger relaxation oscillator (U1)
R1, R4, R3, C1 = 100e3, 100e3, 10e3, 100e-9
beta = R4 / (R1 + R4)
vth = VSAT * beta
f1 = 1 / (2 * R3 * C1 * log((1 + beta) / (1 - beta)))

# Stage 2: damped Miller integrator (U2)
R2, R5, C2 = 10e3, 100e3, 100e-9
adc2 = -R5 / R2
fc2 = 1 / (2 * pi * R5 * C2)
vtri = VSAT / (4 * f1 * R2 * C2)

# Stage 3: Wien-bridge oscillator (U3)
R9, C3, R7, R8 = 100e3, 2.2e-9, 150e3, 10e3
f0 = 1 / (2 * pi * R9 * C3)
av = 1 + R7 / R8

rows = [
    ("U1 switching thresholds", f"+/-{vth:.2f} V  (hysteresis {2 * vth:.1f} V)"),
    ("U1 square-wave frequency", f"{f1:.0f} Hz"),
    ("U2 DC gain / corner", f"{adc2:.0f}  /  {fc2:.1f} Hz"),
    ("U2 triangle peak", f"{vtri:.2f} V"),
    ("U3 Wien-bridge frequency", f"{f0:.0f} Hz"),
    ("U3 loop gain margin", f"Av = {av:.0f}  (needs >= 3 to start; amplitude set by the rails)"),
]
for name, value in rows:
    print(f"{name:28s} {value}")

assert abs(f1 - 455) < 1 and abs(f0 - 723) < 1 and abs(vtri - 6.04) < 0.01
