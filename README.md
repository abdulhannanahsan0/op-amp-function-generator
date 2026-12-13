# Op-Amp Function Generator

A square, triangle and sine generator built from one ADTL084 quad JFET op-amp, taken from hand analysis through LTspice to a working board.

<img src="docs/img/scope-square-triangle-sine.jpg" alt="Oscilloscope captures of the square, triangle and sine outputs" width="100%">

The square (U1), triangle (U2) and sine (U3) outputs of the finished board, measured on a Rigol DS1102E.

## Circuit

<img src="docs/img/ltspice-schematic.png" alt="LTspice schematic of the four op-amp stages" width="900">

All four stages come from a single **ADTL084** package:

```mermaid
flowchart LR
    U1[U1 · Schmitt-trigger<br/>relaxation oscillator] -- square --> U2[U2 · damped<br/>Miller integrator]
    U2 -- triangle --> SW{{SP3T<br/>selector}}
    U1 -- square --> SW
    U3[U3 · Wien-bridge<br/>oscillator] -- sine --> SW
    SW --> U4[U4 · inverting buffer<br/>gain + DC offset]
    U4 --> OUT((OUT))
```

| Stage | Role | Key parts |
|---|---|---|
| **U1** | Comparator with hysteresis that charges and discharges C1 through R3, giving a square wave | R1 = R4 = 100 kΩ, R3 (100 kΩ pot), C1 = 100 nF |
| **U2** | Integrates the square wave into linear ramps. R5 limits DC gain so it can't wind up | R2 = 10 kΩ, R5 = 100 kΩ, C2 = 100 nF, R6 for bias-current cancellation |
| **U3** | RC Wien bridge in positive feedback, with gain set by R7/R8 | R9 = 100 kΩ, C3 = 2.2 nF |
| **U4** | Low-impedance output. The front-panel pots set amplitude and DC offset | R10, R11 pots, R12 = 10 kΩ |

The front panel has three controls: **frequency** (R3), **amplitude** (R10) and **DC offset** (R11), plus an **SP3T switch** that selects the waveform.

## Design equations

**U1: relaxation oscillator.** With β = R4/(R1+R4) = 0.5 and V<sub>sat</sub> ≈ 11 V:

$$V_{TH} = \pm V_{sat}\,\beta = \pm 5.5\ \text{V}, \qquad f_1 = \frac{1}{2R_3C_1\ln\frac{1+\beta}{1-\beta}} \approx 455\ \text{Hz}\ (R_3 = 10\ \text{k}\Omega)$$

Turning the R3 pot sweeps f₁ from about 50 Hz to over 1 kHz.

**U2: damped integrator.**

$$H_2(s) = -\frac{R_5/R_2}{1 + sR_5C_2}, \qquad A_{DC} = -10,\quad f_c = 15.9\ \text{Hz}, \qquad V_{tri,pk} = \frac{V_{sat}}{4f_1R_2C_2} \approx 6.0\ \text{V}$$

Because f₁ ≫ f<sub>c</sub>, the stage behaves as an ideal integrator at the operating frequency, while the DC gain stays bounded.

**U3: Wien bridge.**

$$\beta(j\omega) = \frac{j\omega\tau}{1-\omega^2\tau^2+3j\omega\tau}, \qquad f_0 = \frac{1}{2\pi R_9C_3} \approx 723\ \text{Hz}$$

Oscillation needs A<sub>v</sub> ≥ 3. Here R7/R8 gives A<sub>v</sub> = 16, which guarantees start-up, and the op-amp rails limit the amplitude.

`tools/design_calc.py` reproduces every number above from the schematic values:

```text
$ python3 tools/design_calc.py
U1 switching thresholds      +/-5.50 V  (hysteresis 11.0 V)
U1 square-wave frequency     455 Hz
U2 DC gain / corner          -10  /  15.9 Hz
U2 triangle peak             6.04 V
U3 Wien-bridge frequency     723 Hz
U3 loop gain margin          Av = 16  (needs >= 3 to start; amplitude set by the rails)
```

## Simulation

`simulation/function_generator.asc` opens in LTspice and uses the Analog Devices ADTL084 model with `.tran 10m`.

<img src="docs/img/ltspice-waveforms.png" alt="LTspice transient: square, triangle and sine" width="700">

## Hardware

| Assembled board | PCB layout | PCB 3D |
|---|---|---|
| <img src="docs/img/assembled-board.jpg" width="300"> | <img src="docs/img/pcb-layout.jpg" width="260"> | <img src="docs/img/pcb-3d.jpg" width="260"> |

The circuit was first built on a breadboard, then moved to a perfboard with panel-mounted pots. A two-layer PCB was then laid out for the next revision.

Simulation vs measurement: the measured waveforms agreed with the simulation in shape. The report did not tabulate measured frequencies or amplitudes; the differences it noted come from component tolerances, pot settings and breadboard parasitics. The SP3T switch selected each waveform with no visible loading between stages.

## Bill of materials

| Ref | Value | Purpose |
|---|---|---|
| U1–U4 | ADTL084 | Quad JFET op-amp |
| R1, R4 | 100 kΩ | U1 hysteresis divider |
| R3 | 100 kΩ pot | Frequency |
| R2 / R5 / R6 | 10 kΩ / 100 kΩ / 10 kΩ | Integrator input / damping / bias cancellation |
| R7 / R8 | 150 kΩ / 10 kΩ | Wien-bridge gain |
| R9, C3 | 100 kΩ, 2.2 nF | Wien-bridge frequency |
| R10, R11 | 100 kΩ, 10 kΩ pots | Amplitude, DC offset |
| R12 | 10 kΩ | Buffer feedback |
| C1, C2 | 100 nF | Timing, integration |
| SW1 | SP3T | Waveform select |
| Supply | ±12 V | |

## What I'd improve
1. **Amplitude control on the sine.** Put a JFET or thermistor in place of R8 so the loop settles at a gain of exactly 3, which gives a clean, unclipped sine with lower THD.
2. **One frequency knob.** Gang a pot at R9 with R3 so the sine tracks the square and triangle.
3. **Frequency readout.** An Arduino counter with a 16×2 LCD.
4. **Finish the PCB** to remove the breadboard parasitics.

## Credits

EE-211 Electrical Network Analysis project, NUST, April–May 2026. Team: Abdul Hannan, Abdul Rehman ([@abd-952007](https://github.com/abd-952007)), Amna Khushnood, Ali Raza and Ahmed Ayyaz. This README and `tools/design_calc.py` were written afterwards from the team's report.

## License

None yet. This is a five-person team project, so a licence needs every author's agreement. Until then the usual copyright applies, held jointly by the team.
