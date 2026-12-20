# Airfoil Analysis — Engineering Notes

## Dataset inventory
Six unique polar datasets were received:
- E387 at Re = 40,000 and 50,000
- AG35 at Re = 40,000 and 50,000
- SD7037 at Re = 40,000 and 50,000

A duplicate E387/Re=50,000 export was also received and excluded from the comparison workbook; the original unique file is retained in the raw-data archive.

## How to compare
The principal screening metric is `CL/CD` (section lift-to-drag ratio). For a fair first-pass comparison, the workbook identifies the best sampled `CL/CD` within `0.30 <= CL <= 0.90`. The band is an explicitly chosen moderate-lift screening range, not a confirmed flight operating range. The complete-wing analysis will determine the relevant operating points.

Other recorded quantities include CL, CD, CDp, Cm, upper transition location and lower transition location. Maximum sampled CL is reported separately and must not be confused with a validated stall limit.

## Interpretation cautions
- Some files omit alpha points. This is consistent with solver convergence limitations; missing points are not evidence of a physical discontinuity by themselves.
- Abrupt changes in CL/CD or transition location near high alpha should be treated cautiously.
- The exports state `xtrf = 1.000` on both surfaces. These are forced-transition settings, so Xtr outputs are not being treated as natural transition predictions.
- XFoil is a 2D viscous panel/boundary-layer method. These data do not represent complete finite-wing performance.
- Do not claim CFD validation, experimental validation, or measured glider performance.

## Current engineering decision
AG35 is carried forward as the primary candidate for 3D wing evaluation, with SD7037 retained as a comparison. This decision is provisional and must be checked at wing level. E387 remains documented as a candidate that was analysed but is not currently preferred.

## Reproducibility
Keep the original XFLR5 text polar exports unchanged in `raw_polars/`. The workbook contains parsed numerical columns and derived screening metrics. Record any later reruns separately rather than overwriting source exports.
