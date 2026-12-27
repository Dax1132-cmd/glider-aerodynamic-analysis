# RC Glider Aerodynamic Analysis and Wing Optimisation

Configuration design and aerodynamic modelling of a 150 g hand-launched RC glider, with constrained wing span and chord optimisation in Python. All optimisation results are model predictions and have not been flight-tested.

## 1. Background

The original glider was built for the **GKN Aerospace Sustainable Aviation Technical Challenge**, where our team won **First Place (March 2025)**.

I led the configuration and geometry design, aerodynamic calculations, XFLR5 analysis, prototype construction and modifications. My teammate handled electronics and avionics. We flight-tested and measured performance together. This repository is a later reconstruction from approximate dimensions.

## 2. Methods

- **Airfoil screening:** E387, AG35 and SD7037 compared using XFLR5 2D viscous analysis.
- **Finite-wing analysis:** AG35 and SD7037 compared by Lifting Line Theory at 4.0, 4.6 and 4.8 m/s. AG35 gave 4.2–5.4% higher maximum L/D.
- **Constant-drag model:** CD0 = 0.025 and e = 0.85, used for glide performance estimates.
- **Polar-based model:** AG35 XFoil polars at Re 40,000–80,000 (Ncrit 9), used for optimisation.

## 3. Optimisation formulation

**Variables:** wing span b, chord c and operating lift coefficient CL.

**Objective:** maximise L/D.

| Bound | Range |
|---|---|
| Span | 0.8–1.2 m |
| Chord | 0.10–0.18 m |
| CL | 0.30–0.90 |
| Reynolds number | 40,000–80,000 |

Post-stall polar points are excluded.

**Mass** (geometric scaling from the 40 g wing, plus 110 g fixed):

```math
m = 110 + 40\left(\frac{b}{1.2}\right)\left(\frac{c}{0.15}\right)^2 \text{ g}
```

**Drag:**

```math
C_D = C_{D,p}(C_L, Re) + \frac{C_L^2}{\pi e AR} + \frac{f}{S}
```

where S = bc, AR = b²/S, e = 0.85 and f = 0.0010 m² (assumed fuselage and tail drag area). Profile drag is linearly interpolated between polars, with no extrapolation. Speed follows from lift = weight.

**Solver:** SciPy SLSQP from five starting points, checked with a 101 × 101 span–chord grid.

## 4. Results

| Parameter | Baseline | Optimised |
|---|---:|---:|
| Span | 1.20 m | 1.20 m |
| Chord | 0.15 m | 0.18 m |
| Wing area | 0.180 m² | 0.216 m² |
| Aspect ratio | 8.00 | 6.67 |
| Total mass | 150.0 g | 167.6 g |
| Speed | 5.00 m/s | 5.00 m/s |
| Reynolds number | 49,994 | 60,000 |
| Best-glide CL | 0.534 | 0.497 |
| L/D | 12.05 | 12.60 |

**Predicted L/D gain: 4.56%** over the same-model baseline. The span and chord upper limits are both active, so this is the best design within the bounds, not evidence of an optimum beyond them.

- **Chord limit 0.20 m (sensitivity only):** L/D 12.86.
- **Parasite drag area ±50% (chord ≤ 0.18 m):** L/D 13.41 to 11.90. The preferred geometry is unchanged.

![AG35 wing optimisation contour](results/optimisation/ag35_optimisation_contour.png)

## 5. Flight-test comparison

32 flights from a 2.3 m release height (height and distance measured by tape) gave a mean distance of **27.9 m** (standard deviation 2.0 m).

| Model (baseline geometry) | L/D | Idealised range |
|---|---:|---:|
| Constant drag | 14.62 | 33.6 m |
| Polar-based | 12.05 | 27.7 m |

The constant-drag model overpredicts range. The polar-based estimate is close to the flight mean, but it ignores launch speed, so this is not a validation. The two L/D values come from different models and are not a design improvement.


## 6. Limitations

- The optimised wing has not been built or flight-tested.
- Mass scaling is not a structural validation.
- Fuselage and tail drag area, and e, are assumed values.
- Steady glide only; launch speed and transients are ignored.
- The tail is not optimised, and the optimum's stability has not been checked.
- Some polars have missing angle-of-attack points.
- The constant-drag model has no stall limit.

## 7. Repository structure

- `data/`: airfoil coordinates, flight data and XFLR5 exports
- `src/`: geometry, aerodynamics, performance, wing analysis and optimisation
- `results/`: plots and optimisation outputs
- `xflr5/`: XFLR5 project files
- `main.py`: constant-drag and finite-wing analysis

## 8. How to run

```bash
git clone https://github.com/Dax1132-cmd/glider-aerodynamic-analysis.git
cd glider-aerodynamic-analysis
pip install -r requirements.txt
python main.py                 # baseline analysis
python -m src.optimisation     # wing optimisation
```