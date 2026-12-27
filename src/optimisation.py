
"""
AG35 RC Glider Planform Optimisation
====================================

Primary study:
    Span: 0.80 to 1.20 m
    Chord: 0.10 to 0.18 m

Chord sensitivity:
    Upper chord bound extended to 0.20 m.
    This is a sensitivity case, not the main design result.

Airfoil:
    AG35 only.

Aerodynamic model:
    Profile drag interpolated from five XFoil polars:
    Re = 40,000, 50,000, 60,000, 70,000 and 80,000.

    CD = CDp + CDi + CDparasite

    CDi = CL^2 / (pi * e * AR)
    CDparasite = parasite_drag_area / wing_area

Mass model:
    Wing mass (g) = 40 * (b / 1.20) * (c / 0.15)^2
    Total mass (g) = 110 + wing mass

Optimisation:
    SciPy SLSQP with multiple starting points.
    Fine-grid verification.
    Parasite-drag sensitivity at +/-50%.

Important limitations:
    - Predicted aerodynamic optimum, not flight-tested.
    - No structural strength or stiffness validation.
    - Fuselage/tail parasite drag area is an engineering estimate.
    - Chord upper bound of 0.18 m is an assumed design bound.
    - Steady-glide speed uses the same lift-equals-weight
      approximation as the previous model.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from scipy.optimize import minimize


# ============================================================
# PATHS AND CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data" / "xflr5"

OUTPUT_DIR = ROOT / "results" / "optimisation"


# Available AG35 XFoil polars
RE_VALUES = [
    40000,
    50000,
    60000,
    70000,
    80000
]


# Flight and aerodynamic constants
RHO = 1.225
NU = 1.5e-5
GRAVITY = 9.81

OSWALD_E = 0.85


# Main geometry constraints
SPAN_MIN = 0.80
SPAN_MAX = 1.20

CHORD_MIN = 0.10
CHORD_MAX = 0.18


# Expanded chord sensitivity only
SENSITIVITY_CHORD_MAX = 0.20


# Reynolds and stall constraints
RE_MIN = 40000.0
RE_MAX = 80000.0

CL_MIN = 0.30
CL_MAX = 0.90


# Baseline geometry
BASELINE_SPAN = 1.20
BASELINE_CHORD = 0.15


# Equivalent fuselage and tail parasite drag area
# Assumed estimate, not fitted to flight data.
PARASITE_DRAG_AREA = 0.0010


# Numerical resolution
CL_SEARCH_POINTS = 401

FINE_GRID_SPAN_POINTS = 101
FINE_GRID_CHORD_POINTS = 101

CONTOUR_GRID_SPAN_POINTS = 61
CONTOUR_GRID_CHORD_POINTS = 61


# ============================================================
# POLAR FILE LOOKUP
# ============================================================

def find_polar_file(reynolds):
    """
    Locate the AG35 polar file.

    Expected examples:
        T1_Re0.040_M0.00_N9.0 AG.txt
        T1_Re0.060_M0.00_N9.0 AG.txt

    Also accepts files without the ' AG' suffix.
    """

    reynolds_label = f"{reynolds / 1_000_000:.3f}"

    stem = (
        f"T1_Re{reynolds_label}"
        f"_M0.00_N9.0"
    )

    candidates = [
        DATA_DIR / f"{stem} AG.txt",
        DATA_DIR / f"{stem}.txt"
    ]

    for path in candidates:
        if path.exists():
            return path

    raise FileNotFoundError(
        f"Could not find AG35 polar for Re={reynolds}.\n"
        f"Checked:\n"
        + "\n".join(str(path) for path in candidates)
    )


# ============================================================
# LOAD XFOIL POLAR
# ============================================================

def load_polar(reynolds):
    """
    Read alpha, CL, CD and CDp from an XFoil text export.
    """

    path = find_polar_file(reynolds)

    rows = []

    with path.open(
        "r",
        encoding="utf-8",
        errors="replace"
    ) as file:

        for line in file:

            values = line.split()

            if len(values) < 4:
                continue

            try:
                alpha = float(values[0])
                cl = float(values[1])
                cd = float(values[2])
                cdp = float(values[3])

            except ValueError:
                continue

            rows.append({
                "alpha": alpha,
                "CL": cl,
                "CD": cd,
                "CDp": cdp
            })

    dataframe = pd.DataFrame(rows)

    if dataframe.empty:
        raise ValueError(
            f"No numerical polar data found in {path.name}"
        )

    if dataframe.isna().any().any():
        raise ValueError(
            f"Invalid numerical data in {path.name}"
        )

    if (dataframe["CDp"] <= 0).any():
        raise ValueError(
            f"Non-positive CDp found in {path.name}"
        )

    dataframe = (
        dataframe.sort_values("alpha")
        .drop_duplicates("alpha")
        .reset_index(drop=True)
    )

    return dataframe


# ============================================================
# POLAR QUALITY CHECKS
# ============================================================

def check_polar_quality(raw_polars):
    """
    Report missing alpha points and retain the ascending
    pre-stall branch for interpolation.

    The exports do not contain explicit XFoil convergence
    flags, so missing points are reported rather than
    automatically labelled as unconverged.
    """

    expected_alpha = np.round(
        np.arange(-4.0, 12.0 + 0.001, 0.5),
        3
    )

    usable_polars = {}

    print("\n" + "=" * 65)
    print("AG35 POLAR DATA QUALITY")
    print("=" * 65)

    for reynolds, dataframe in raw_polars.items():

        actual_alpha = np.round(
            dataframe["alpha"].to_numpy(),
            3
        )

        missing_alpha = sorted(
            set(expected_alpha) - set(actual_alpha)
        )

        print(
            f"Re {reynolds:6d}: "
            f"{len(dataframe):2d} rows | "
            f"missing alpha: {missing_alpha}"
        )

        # Identify the maximum-CL point.
        maximum_index = dataframe["CL"].idxmax()

        # Retain ascending pre-stall branch only.
        pre_stall = dataframe.loc[
            :maximum_index
        ].copy()

        pre_stall = pre_stall[
            pre_stall["CL"] >= 0
        ].copy()

        pre_stall = (
            pre_stall.sort_values("CL")
            .drop_duplicates("CL")
            .reset_index(drop=True)
        )

        if len(pre_stall) < 5:
            raise ValueError(
                f"Insufficient pre-stall data at Re={reynolds}"
            )

        if pre_stall["CL"].max() < CL_MAX:
            raise ValueError(
                f"Re={reynolds} polar does not cover "
                f"CL={CL_MAX:.2f}"
            )

        usable_polars[reynolds] = pre_stall

    print(
        "\nExplicit convergence flags are not present "
        "in the supplied text exports."
    )

    print(
        "Post-stall points are excluded from interpolation."
    )

    return usable_polars


# ============================================================
# MASS MODEL
# ============================================================

def calculate_mass(span, chord):
    """
    Calculate wing and total aircraft mass.

    Wing mass scales geometrically from the 40 g baseline.
    """

    wing_mass_g = (
        40.0
        * (span / 1.20)
        * (chord / 0.15) ** 2
    )

    total_mass_g = 110.0 + wing_mass_g

    total_mass_kg = total_mass_g / 1000.0

    return wing_mass_g, total_mass_g, total_mass_kg


# ============================================================
# PROFILE DRAG INTERPOLATION
# ============================================================

def interpolate_profile_drag(cl, reynolds, polars):
    """
    Interpolate CDp across CL at each supplied Reynolds number,
    then interpolate across Reynolds number.

    Extrapolation is not permitted.
    """

    if not RE_MIN <= reynolds <= RE_MAX:
        return None

    if not CL_MIN <= cl <= CL_MAX:
        return None

    cdp_values = []

    for re_value in RE_VALUES:

        dataframe = polars[re_value]

        cl_data = dataframe["CL"].to_numpy()
        cdp_data = dataframe["CDp"].to_numpy()

        if cl < cl_data.min() or cl > cl_data.max():
            return None

        cdp = np.interp(
            cl,
            cl_data,
            cdp_data
        )

        cdp_values.append(cdp)

    return float(
        np.interp(
            reynolds,
            RE_VALUES,
            cdp_values
        )
    )


# ============================================================
# DESIGN EVALUATION
# ============================================================

def evaluate_design(
    span,
    chord,
    cl,
    polars,
    parasite_area=PARASITE_DRAG_AREA
):
    """
    Evaluate one geometry at one CL.
    """

    if span <= 0 or chord <= 0 or cl <= 0:
        return None

    area = span * chord

    aspect_ratio = span / chord

    wing_mass_g, total_mass_g, mass_kg = calculate_mass(
        span,
        chord
    )

    weight = mass_kg * GRAVITY

    # Retain the same speed approximation as the previous model.
    velocity = np.sqrt(
        (2.0 * weight)
        / (RHO * area * cl)
    )

    reynolds = velocity * chord / NU

    if not RE_MIN <= reynolds <= RE_MAX:
        return None

    cdp = interpolate_profile_drag(
        cl,
        reynolds,
        polars
    )

    if cdp is None:
        return None

    cdi = (
        cl ** 2
        / (np.pi * OSWALD_E * aspect_ratio)
    )

    cd_parasite = parasite_area / area

    cd_total = cdp + cdi + cd_parasite

    glide_ratio = cl / cd_total

    return {
        "span": float(span),
        "chord": float(chord),
        "area": float(area),
        "AR": float(aspect_ratio),
        "wing_mass_g": float(wing_mass_g),
        "mass_g": float(total_mass_g),
        "speed": float(velocity),
        "Re": float(reynolds),
        "CL": float(cl),
        "CDp": float(cdp),
        "CDi": float(cdi),
        "CD_parasite": float(cd_parasite),
        "CD_total": float(cd_total),
        "LD": float(glide_ratio)
    }


# ============================================================
# BEST CL FOR A FIXED GEOMETRY
# ============================================================

def find_best_cl(
    span,
    chord,
    polars,
    parasite_area=PARASITE_DRAG_AREA,
    cl_points=CL_SEARCH_POINTS
):
    """
    Find the best feasible CL for one geometry.
    """

    cl_values = np.linspace(
        CL_MIN,
        CL_MAX,
        cl_points
    )

    candidates = []

    for cl in cl_values:

        design = evaluate_design(
            span,
            chord,
            cl,
            polars,
            parasite_area
        )

        if design is not None:
            candidates.append(design)

    if not candidates:
        return None

    return max(
        candidates,
        key=lambda design: design["LD"]
    )


# ============================================================
# SLSQP OPTIMISATION
# ============================================================

def optimise(
    polars,
    parasite_area=PARASITE_DRAG_AREA,
    chord_max=CHORD_MAX
):
    """
    Optimise span, chord and CL using SLSQP.

    Reynolds constraints are enforced directly.
    """

    def objective(x):

        design = evaluate_design(
            x[0],
            x[1],
            x[2],
            polars,
            parasite_area
        )

        if design is None:
            return 1e4

        return -design["LD"]

    def reynolds_lower_constraint(x):

        span, chord, cl = x

        velocity = np.sqrt(
            (
                2.0
                * calculate_mass(span, chord)[2]
                * GRAVITY
            )
            / (RHO * span * chord * cl)
        )

        reynolds = velocity * chord / NU

        return (
            reynolds - RE_MIN
        ) / 10000.0

    def reynolds_upper_constraint(x):

        span, chord, cl = x

        velocity = np.sqrt(
            (
                2.0
                * calculate_mass(span, chord)[2]
                * GRAVITY
            )
            / (RHO * span * chord * cl)
        )

        reynolds = velocity * chord / NU

        return (
            RE_MAX - reynolds
        ) / 10000.0

    constraints = [
        {
            "type": "ineq",
            "fun": reynolds_lower_constraint
        },
        {
            "type": "ineq",
            "fun": reynolds_upper_constraint
        }
    ]

    bounds = [
        (SPAN_MIN, SPAN_MAX),
        (CHORD_MIN, chord_max),
        (CL_MIN, CL_MAX)
    ]

    starting_points = [
        [1.20, 0.15, 0.38],
        [1.10, 0.14, 0.40],
        [1.00, 0.16, 0.45],
        [0.90, 0.12, 0.50],
        [1.15, min(0.17, chord_max), 0.35]
    ]

    solutions = []

    for start in starting_points:

        initial = [
            np.clip(start[0], SPAN_MIN, SPAN_MAX),
            np.clip(start[1], CHORD_MIN, chord_max),
            np.clip(start[2], CL_MIN, CL_MAX)
        ]

        result = minimize(
            objective,
            initial,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={
                "maxiter": 500,
                "ftol": 1e-10,
                "disp": False
            }
        )

        if not result.success:
            continue

        design = evaluate_design(
            result.x[0],
            result.x[1],
            result.x[2],
            polars,
            parasite_area
        )

        if design is not None:
            design["solver_success"] = True
            solutions.append(design)

    if not solutions:
        raise RuntimeError(
            "SLSQP failed to find a feasible solution. "
            "Check the polar files and constraints."
        )

    best = max(
        solutions,
        key=lambda design: design["LD"]
    )

    return best, solutions


# ============================================================
# FINE GRID VERIFICATION
# ============================================================

def run_fine_grid(
    polars,
    chord_max=CHORD_MAX,
    parasite_area=PARASITE_DRAG_AREA
):
    """
    Evaluate a dense span/chord grid and optimise CL at
    each grid point.
    """

    spans = np.linspace(
        SPAN_MIN,
        SPAN_MAX,
        FINE_GRID_SPAN_POINTS
    )

    chords = np.linspace(
        CHORD_MIN,
        chord_max,
        FINE_GRID_CHORD_POINTS
    )

    results = []

    for span in spans:

        for chord in chords:

            design = find_best_cl(
                span,
                chord,
                polars,
                parasite_area,
                cl_points=CL_SEARCH_POINTS
            )

            if design is not None:
                results.append(design)

    if not results:
        raise RuntimeError(
            "Fine grid produced no feasible designs."
        )

    dataframe = pd.DataFrame(results)

    best_index = dataframe["LD"].idxmax()

    best_design = dataframe.loc[
        best_index
    ].to_dict()

    return best_design, dataframe


# ============================================================
# ACTIVE CONSTRAINT REPORT
# ============================================================

def report_active_constraints(
    design,
    chord_max=CHORD_MAX
):

    tolerance = 1e-4

    active = []

    if abs(design["span"] - SPAN_MAX) < tolerance:
        active.append("Maximum span: 1.20 m")

    if abs(design["span"] - SPAN_MIN) < tolerance:
        active.append("Minimum span: 0.80 m")

    if abs(design["chord"] - chord_max) < tolerance:
        active.append(
            f"Maximum chord: {chord_max:.2f} m"
        )

    if abs(design["chord"] - CHORD_MIN) < tolerance:
        active.append("Minimum chord: 0.10 m")

    if abs(design["Re"] - RE_MIN) < 10:
        active.append("Minimum Reynolds number")

    if abs(design["Re"] - RE_MAX) < 10:
        active.append("Maximum Reynolds number")

    if abs(design["CL"] - CL_MAX) < 1e-3:
        active.append("Maximum CL / stall limit")

    if abs(design["CL"] - CL_MIN) < 1e-3:
        active.append("Minimum CL")

    if not active:
        active.append("No explicit bound active")

    print("\nActive constraints:")

    for item in active:
        print(f"  - {item}")


# ============================================================
# PRINT DESIGN
# ============================================================

def print_design(label, design):

    print("\n" + "=" * 65)
    print(label)
    print("=" * 65)

    print(f"Span                 : {design['span']:.4f} m")
    print(f"Chord                : {design['chord']:.4f} m")
    print(f"Wing area            : {design['area']:.4f} m²")
    print(f"Aspect ratio         : {design['AR']:.4f}")

    print(f"Wing mass            : {design['wing_mass_g']:.2f} g")
    print(f"Total mass           : {design['mass_g']:.2f} g")

    print(f"Speed                : {design['speed']:.3f} m/s")
    print(f"Reynolds number      : {design['Re']:.0f}")
    print(f"Best-glide CL        : {design['CL']:.4f}")

    print("\nDrag breakdown:")

    print(f"Profile CD           : {design['CDp']:.6f}")
    print(f"Induced CD           : {design['CDi']:.6f}")
    print(f"Parasite CD          : {design['CD_parasite']:.6f}")
    print(f"Total CD             : {design['CD_total']:.6f}")

    print(f"\nPredicted maximum L/D: {design['LD']:.4f}")


# ============================================================
# CONTOUR PLOT
# ============================================================

def plot_contour(
    grid,
    baseline,
    optimum,
    chord_max=CHORD_MAX,
    filename="ag35_optimisation_contour.png"
):

    plt.figure(figsize=(9, 6))

    contour = plt.tricontourf(
        grid["span"],
        grid["chord"],
        grid["LD"],
        levels=25
    )

    plt.colorbar(
        contour,
        label="Predicted maximum L/D"
    )

    plt.scatter(
        baseline["span"],
        baseline["chord"],
        marker="o",
        s=100,
        label="Baseline"
    )

    plt.scatter(
        optimum["span"],
        optimum["chord"],
        marker="*",
        s=200,
        label="SLSQP optimum"
    )

    plt.xlabel("Wingspan (m)")
    plt.ylabel("Chord (m)")

    plt.title(
        f"AG35 Planform Optimisation "
        f"(Chord limit = {chord_max:.2f} m)"
    )

    plt.xlim(SPAN_MIN, SPAN_MAX)
    plt.ylim(CHORD_MIN, chord_max)

    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    plt.savefig(
        OUTPUT_DIR / filename,
        dpi=300
    )

    plt.close()


# ============================================================
# PARASITE DRAG SENSITIVITY
# ============================================================

def run_parasite_sensitivity(polars):

    print("\n" + "=" * 65)
    print("PARASITE DRAG SENSITIVITY")
    print("=" * 65)

    rows = []

    for factor in [0.5, 1.0, 1.5]:

        parasite_area = (
            PARASITE_DRAG_AREA * factor
        )

        optimum, _ = optimise(
            polars,
            parasite_area=parasite_area,
            chord_max=CHORD_MAX
        )

        rows.append({
            "parasite_factor": factor,
            "parasite_area_m2": parasite_area,
            "span_m": optimum["span"],
            "chord_m": optimum["chord"],
            "mass_g": optimum["mass_g"],
            "speed_mps": optimum["speed"],
            "Re": optimum["Re"],
            "CL": optimum["CL"],
            "CDp": optimum["CDp"],
            "CDi": optimum["CDi"],
            "CD_parasite": optimum["CD_parasite"],
            "CD_total": optimum["CD_total"],
            "predicted_LD": optimum["LD"]
        })

        print(
            f"\nParasite drag factor: {factor:.1f}"
        )

        print(
            f"Span: {optimum['span']:.4f} m | "
            f"Chord: {optimum['chord']:.4f} m | "
            f"Mass: {optimum['mass_g']:.2f} g"
        )

        print(
            f"Re: {optimum['Re']:.0f} | "
            f"CL: {optimum['CL']:.4f} | "
            f"L/D: {optimum['LD']:.4f}"
        )

    dataframe = pd.DataFrame(rows)

    dataframe.to_csv(
        OUTPUT_DIR / "parasite_drag_sensitivity.csv",
        index=False
    )

    return dataframe


# ============================================================
# MAIN
# ============================================================

def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # LOAD ALL FIVE POLARS
    # --------------------------------------------------------

    raw_polars = {
        reynolds: load_polar(reynolds)
        for reynolds in RE_VALUES
    }

    polars = check_polar_quality(raw_polars)

    print("\nAll five AG35 polars loaded successfully.")

    # --------------------------------------------------------
    # BASELINE
    # --------------------------------------------------------

    baseline = find_best_cl(
        BASELINE_SPAN,
        BASELINE_CHORD,
        polars
    )

    if baseline is None:
        raise RuntimeError(
            "Baseline design is infeasible."
        )

    print_design(
        "BASELINE DESIGN",
        baseline
    )

    # --------------------------------------------------------
    # MAIN SLSQP OPTIMUM: CHORD <= 0.18 m
    # --------------------------------------------------------

    optimum, solver_solutions = optimise(
        polars,
        parasite_area=PARASITE_DRAG_AREA,
        chord_max=CHORD_MAX
    )

    print_design(
        "MAIN PREDICTED OPTIMUM: CHORD <= 0.18 m",
        optimum
    )

    improvement = (
        optimum["LD"] / baseline["LD"] - 1.0
    ) * 100.0

    print(
        f"\nPredicted L/D improvement: {improvement:.2f}%"
    )

    print(
        f"Successful SLSQP starts: "
        f"{len(solver_solutions)} / 5"
    )

    report_active_constraints(
        optimum,
        chord_max=CHORD_MAX
    )

    # --------------------------------------------------------
    # FINE GRID VERIFICATION
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("FINE GRID VERIFICATION")
    print("=" * 65)

    fine_optimum, fine_grid = run_fine_grid(
        polars,
        chord_max=CHORD_MAX
    )

    print_design(
        "FINE GRID BEST DESIGN",
        fine_optimum
    )

    grid_difference = (
        fine_optimum["LD"] - optimum["LD"]
    )

    print(
        f"\nSLSQP L/D: {optimum['LD']:.6f}"
    )

    print(
        f"Fine-grid L/D: {fine_optimum['LD']:.6f}"
    )

    print(
        f"Fine-grid minus SLSQP: {grid_difference:.6f}"
    )

    print(
        f"Fine-grid design count: {len(fine_grid)}"
    )

    fine_grid.to_csv(
        OUTPUT_DIR / "fine_grid_verification.csv",
        index=False
    )

    # --------------------------------------------------------
    # MAIN CONTOUR
    # --------------------------------------------------------

    plot_contour(
        fine_grid,
        baseline,
        optimum,
        chord_max=CHORD_MAX,
        filename="ag35_optimisation_contour.png"
    )

    # --------------------------------------------------------
    # CHORD SENSITIVITY: 0.20 m
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("CHORD LIMIT SENSITIVITY: 0.20 m")
    print("=" * 65)

    expanded_optimum, expanded_solutions = optimise(
        polars,
        parasite_area=PARASITE_DRAG_AREA,
        chord_max=SENSITIVITY_CHORD_MAX
    )

    print_design(
        "EXPANDED-CHORD SENSITIVITY OPTIMUM",
        expanded_optimum
    )

    expanded_improvement = (
        expanded_optimum["LD"] / baseline["LD"] - 1.0
    ) * 100.0

    print(
        f"\nPredicted improvement: "
        f"{expanded_improvement:.2f}%"
    )

    report_active_constraints(
        expanded_optimum,
        chord_max=SENSITIVITY_CHORD_MAX
    )

    expanded_grid_best, expanded_grid = run_fine_grid(
        polars,
        chord_max=SENSITIVITY_CHORD_MAX
    )

    print(
        f"\nExpanded-chord fine-grid L/D: "
        f"{expanded_grid_best['LD']:.6f}"
    )

    expanded_grid.to_csv(
        OUTPUT_DIR / "expanded_chord_grid.csv",
        index=False
    )

    plot_contour(
        expanded_grid,
        baseline,
        expanded_optimum,
        chord_max=SENSITIVITY_CHORD_MAX,
        filename="ag35_expanded_chord_contour.png"
    )

    # --------------------------------------------------------
    # PARASITE DRAG SENSITIVITY
    # --------------------------------------------------------

    sensitivity = run_parasite_sensitivity(
        polars
    )

    # --------------------------------------------------------
    # SUMMARY CSV
    # --------------------------------------------------------

    summary_rows = [
        {
            "case": "Baseline",
            **baseline
        },
        {
            "case": "Main optimum - chord max 0.18 m",
            **optimum
        },
        {
            "case": "Expanded chord - max 0.20 m",
            **expanded_optimum
        }
    ]

    summary = pd.DataFrame(summary_rows)

    summary.to_csv(
        OUTPUT_DIR / "optimisation_summary.csv",
        index=False
    )

    print("\n" + "=" * 65)
    print("OPTIMISATION COMPLETE")
    print("=" * 65)

    print(f"Baseline L/D: {baseline['LD']:.4f}")
    print(f"Main optimum L/D: {optimum['LD']:.4f}")
    print(f"Main improvement: {improvement:.2f}%")

    print(
        f"Expanded-chord L/D: "
        f"{expanded_optimum['LD']:.4f}"
    )

    print(
        f"Expanded-chord improvement: "
        f"{expanded_improvement:.2f}%"
    )

    print(f"\nResults saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
