# Low-Reynolds-Number Airfoil Comparison

## Project stage
Stage 1 — preliminary 2D airfoil screening for the reconstructed unpowered RC glider.

## Objective
Compare three candidate airfoils (E387, AG35 and SD7037) at Reynolds numbers 40,000 and 50,000 using XFLR5/XFoil-generated polars.

## Analysis conditions
- XFLR5 version recorded in exports: 6.62
- Mach number: 0.0
- Ncrit: 9.0
- Forced transition locations in exported polar headers: xtrf = 1.000 (top and bottom)
- Reynolds numbers: 40,000 and 50,000
- Angle-of-attack samples vary slightly between exports because some points did not converge.

## Files
- `Airfoil_Polar_Comparison.xlsx`: summary metrics and numerical polar tables.
- `raw_polars/`: original XFLR5 text exports. These are retained as the source data.
- `Airfoil_Analysis_Notes.md`: interpretation, assumptions and limitations.

## Preliminary interpretation
AG35 is the current candidate carried forward for 3D wing evaluation. This is a **provisional selection**, not a validated final winner. The 2D polars indicate favourable drag performance in the moderate-lift screening region, but the complete wing must still be evaluated for finite-wing effects, induced drag, stability and trim.

The screening workbook reports the highest sampled L/D within the selected interval `0.30 <= CL <= 0.90`. This interval is a practical comparison window, not a measured flight operating envelope. The result should not be interpreted as the complete glider's maximum L/D.

## Important limitations
1. These are numerical 2D airfoil predictions, not wind-tunnel or flight-test measurements.
2. Low-Reynolds-number XFoil predictions can be sensitive to transition assumptions and convergence.
3. Some angle-of-attack samples are absent. Missing samples were not fabricated or silently interpolated in the raw data sheets.
4. `xtrf = 1.000` is a forced-transition setting at the trailing edge; therefore, transition-location outputs should not be presented as a free-transition prediction without qualification.
5. The airfoil polar does not include the complete finite-wing induced-drag and 3D effects.
6. The reconstructed glider geometry and operating speed are estimates; actual flight conditions have not yet been measured.

## Next stage
Create the 3D wing model in XFLR5 using AG35 as the primary candidate and SD7037 as a comparison. Evaluate wing-level aerodynamic performance and stability under consistent geometry and operating conditions.
