
"""
RC GLIDER - COMPLETE ENGINEERING ANALYSIS

Project:
Aerodynamic Reconstruction and Performance Evaluation
of a Lightweight Hand-Launched RC Glider.

Analysis modules:
1. Aircraft geometry
2. Analytical aerodynamics
3. Steady-glide performance
4. Theoretical glide range and endurance
5. XFLR5 finite-wing airfoil comparison

Note:
Analytical predictions and XFLR5 numerical predictions
are separate modelling approaches. Neither is presented
as experimentally validated aircraft performance.
"""

from pathlib import Path

from src.geometry import GliderGeometry
from src.aerodynamics import Aerodynamics
from src.performance import GlidePerformance
from src.wing_analysis import WingAnalysis


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

RELEASE_HEIGHT = 2.30  # Measured hand-launch release height (m)

ANALYSIS_CL = 0.80

CL_MIN = 0.20

# Provisional operating limit based on available XFLR5 data.
# This is not a confirmed experimental stall limit.
CL_MAX = 0.91

CL_POINTS = 1000


# --------------------------------------------------
# 1. AIRCRAFT GEOMETRY
# --------------------------------------------------

def run_geometry_analysis():

    print("\n" + "=" * 60)
    print("1. AIRCRAFT GEOMETRY")
    print("=" * 60)

    geometry = GliderGeometry()

    geometry.display_parameters()

    return geometry


# --------------------------------------------------
# 2. ANALYTICAL AERODYNAMIC ANALYSIS
# --------------------------------------------------

def run_aerodynamic_analysis(geometry):

    print("\n" + "=" * 60)
    print("2. ANALYTICAL AERODYNAMIC ANALYSIS")
    print("=" * 60)

    aerodynamics = Aerodynamics(
        geometry=geometry
    )

    aerodynamics.display_results(ANALYSIS_CL)

    return aerodynamics


# --------------------------------------------------
# 3. GLIDE PERFORMANCE ANALYSIS
# --------------------------------------------------

def run_performance_analysis(geometry, aerodynamics):

    print("\n" + "=" * 60)
    print("3. STEADY-GLIDE PERFORMANCE")
    print("=" * 60)

    glide = GlidePerformance(
        geometry,
        aerodynamics
    )

    analysis = glide.calculate_performance_range(
        cl_min=CL_MIN,
        cl_max=CL_MAX,
        points=CL_POINTS
    )

    glide.display_results(analysis)

    # --------------------------------------------------
    # THEORETICAL RANGE AND ENDURANCE
    # --------------------------------------------------

    best_glide = analysis["best_glide"]

    minimum_sink = analysis["minimum_sink"]

    range_results = glide.calculate_range_and_endurance(
        release_height=RELEASE_HEIGHT,
        best_glide=best_glide,
        minimum_sink=minimum_sink
    )

    print("\nTHEORETICAL GLIDE RANGE AND ENDURANCE")
    print("-" * 45)

    print(
        f"Measured release height : "
        f"{range_results['release_height_m']:.2f} m"
    )

    print(
        f"Theoretical glide range  : "
        f"{range_results['theoretical_glide_range_m']:.2f} m"
    )

    print(
        f"Theoretical endurance    : "
        f"{range_results['theoretical_endurance_s']:.2f} s"
    )

    # Generate performance plots
    glide.plot_performance(analysis)

    return analysis, range_results


# --------------------------------------------------
# 4. XFLR5 FINITE-WING ANALYSIS
# --------------------------------------------------

def run_wing_analysis():

    print("\n" + "=" * 60)
    print("4. XFLR5 FINITE-WING ANALYSIS")
    print("=" * 60)

    wing = WingAnalysis()

    # Verify expected files before running
    missing_files = []

    for relative_path in wing.file_map.values():

        file_path = wing.data_directory / relative_path

        if not file_path.exists():
            missing_files.append(file_path)

    if missing_files:

        print("\nXFLR5 analysis skipped.")
        print("The following data files are missing:")

        for file_path in missing_files:
            print(f" - {file_path}")

        return None, None

    try:

        performance, comparison = wing.run_analysis()

        return performance, comparison

    except (ValueError, OSError, KeyError) as error:

        print("\nXFLR5 analysis could not be completed.")
        print(f"Reason: {error}")

        return None, None


# --------------------------------------------------
# 5. FINAL ENGINEERING SUMMARY
# --------------------------------------------------

def display_final_summary(
    geometry,
    analysis,
    range_results,
    wing_performance
):

    best_glide = analysis["best_glide"]

    minimum_sink = analysis["minimum_sink"]

    print("\n" + "=" * 60)
    print("             FINAL ENGINEERING SUMMARY")
    print("=" * 60)

    print("\nAIRCRAFT CONFIGURATION")

    print(f"Wingspan              : {geometry.wingspan:.3f} m")
    print(f"Wing chord            : {geometry.chord:.3f} m")
    print(f"Wing area             : {geometry.wing_area:.4f} m^2")
    print(f"Aspect ratio          : {geometry.aspect_ratio:.2f}")
    print(f"Aircraft mass         : {geometry.mass:.3f} kg")
    print(f"Wing loading          : {geometry.wing_loading:.3f} N/m^2")

    print("\nANALYTICAL PERFORMANCE")

    print(
        f"Maximum L/D           : "
        f"{best_glide['glide_ratio']:.3f}"
    )

    print(
        f"Best-glide CL         : "
        f"{best_glide['cl']:.4f}"
    )

    print(
        f"Best-glide speed      : "
        f"{best_glide['velocity_mps']:.3f} m/s"
    )

    print(
        f"Glide angle           : "
        f"{best_glide['glide_angle_deg']:.3f} deg"
    )

    print(
        f"Minimum sink rate     : "
        f"{minimum_sink['sink_rate_mps']:.4f} m/s"
    )

    print(
        f"Minimum-sink speed    : "
        f"{minimum_sink['velocity_mps']:.3f} m/s"
    )

    print("\nTHEORETICAL FLIGHT ESTIMATES")

    print(
        f"Measured release height : "
        f"{range_results['release_height_m']:.2f} m"
    )

    print(
        f"Glide range             : "
        f"{range_results['theoretical_glide_range_m']:.2f} m"
    )

    print(
        f"Endurance               : "
        f"{range_results['theoretical_endurance_s']:.2f} s"
    )

    print("\nXFLR5 ANALYSIS")

    if wing_performance is not None:

        print("Finite-wing comparison completed.")

        print(
            "See data/processed/ for numerical results."
        )

    else:

        print("Finite-wing comparison unavailable.")

    print("\n" + "=" * 60)
    print("           PROJECT ANALYSIS COMPLETED")
    print("=" * 60)


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():

    print("\n")
    print("=" * 60)
    print("       RC GLIDER ENGINEERING ANALYSIS")
    print("=" * 60)

    # 1. Geometry
    geometry = run_geometry_analysis()

    # 2. Aerodynamics
    aerodynamics = run_aerodynamic_analysis(geometry)

    # 3. Performance
    analysis, range_results = run_performance_analysis(
        geometry,
        aerodynamics
    )

    # 4. XFLR5 analysis
    wing_performance, comparison = run_wing_analysis()

    # 5. Final summary
    display_final_summary(
        geometry,
        analysis,
        range_results,
        wing_performance
    )


if __name__ == "__main__":

    main()
