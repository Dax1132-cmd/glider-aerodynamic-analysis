
# RC Glider Aerodynamic Analysis

## Project Overview
Aerodynamic reconstruction and performance evaluation of a lightweight, unpowered hand-launched RC glider.

## Stage 1 — 2D Airfoil Comparison
Compared E387, AG35 and SD7037 using XFLR5/XFoil at Reynolds numbers of 40,000 and 50,000.

**Analysis conditions:**
- XFLR5: 6.62
- Mach: 0
- Ncrit: 9
- Forced transition: xtrf = 1.000 (top and bottom)

**Outcome:** AG35 was provisionally selected for finite-wing evaluation based on its favourable drag performance in the selected moderate-lift range (0.30 ≤ CL ≤ 0.90).

## Stage 2 — Finite-Wing Analysis
Evaluated AG35 and SD7037 using XFLR5 LLT for a reconstructed rectangular wing:

- Wingspan: 1.2 m
- Chord: 0.15 m
- Wing area: 0.18 m²
- Aspect ratio: 8
- Flight speeds: 4.0, 4.6 and 4.8 m/s

AG35 showed a higher maximum L/D across the three evaluated speeds.

## Stage 3 — Python Performance Analysis
Developed a Python model to estimate:
- Aircraft geometry and wing loading
- Lift and drag coefficients
- Reynolds number
- Best-glide condition and maximum L/D
- Minimum sink rate
- Theoretical glide range and endurance

## Key Analytical Results
- Maximum L/D: 14.616
- Best-glide speed: 4.268 m/s
- Glide angle: 3.914°
- Minimum sink rate: 0.2553 m/s
- Estimated glide range: 33.62 m
- Estimated endurance: 9.01 s

## Limitations
- Results are numerical and analytical predictions, not experimental validation.
- Original aircraft geometry and operating conditions are reconstructed estimates.
- Low-Reynolds-number predictions are sensitive to transition assumptions and convergence.
- Stability and trim have not been fully validated.
- Glide range and endurance assume idealised steady-flight conditions.

## Tools
Python, NumPy, Pandas, Matplotlib, SciPy and XFLR5.
