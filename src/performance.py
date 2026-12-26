
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path


class GlidePerformance:
    """
    Calculates the steady-glide performance of an unpowered aircraft.

    The aerodynamic model uses a parabolic drag polar:

        CD = CD0 + k * CL^2

    Results are analytical predictions, not experimental measurements.
    """

    def __init__(self, geometry, aerodynamics):

        self.geometry = geometry
        self.aero = aerodynamics

        self.weight = geometry.weight
        self.wing_area = geometry.wing_area
        self.air_density = aerodynamics.rho

        if self.weight <= 0:
            raise ValueError("Aircraft weight must be positive.")

        if self.wing_area <= 0:
            raise ValueError("Wing area must be positive.")

        if self.air_density <= 0:
            raise ValueError("Air density must be positive.")

    def calculate_equilibrium(self, cl):
        """
        Calculate steady-glide performance at a specified lift coefficient.

        Parameters
        ----------
        cl : float
            Lift coefficient.

        Returns
        -------
        dict
            Glide angle, velocity, sink rate, horizontal speed,
            drag coefficient and glide ratio.
        """

        if not np.isfinite(cl) or cl <= 0:
            raise ValueError("Lift coefficient must be positive and finite.")

        cd = self.aero.calculate_drag_coefficient(cl)

        if cd <= 0 or not np.isfinite(cd):
            raise ValueError("Drag coefficient must be positive and finite.")

        # Glide angle: tan(gamma) = CD / CL
        gamma = np.arctan(cd / cl)

        # Vertical force equilibrium: L = W*cos(gamma)
        dynamic_pressure = (
            self.weight * np.cos(gamma)
            / (self.wing_area * cl)
        )

        velocity = np.sqrt(
            2 * dynamic_pressure / self.air_density
        )

        sink_rate = velocity * np.sin(gamma)

        horizontal_speed = velocity * np.cos(gamma)

        glide_ratio = cl / cd

        return {
            "cl": cl,
            "cd": cd,
            "glide_angle_deg": np.degrees(gamma),
            "velocity_mps": velocity,
            "horizontal_speed_mps": horizontal_speed,
            "sink_rate_mps": sink_rate,
            "glide_ratio": glide_ratio
        }

    def calculate_performance_range(
        self,
        cl_min=0.2,
        cl_max=1.4,
        points=1000
    ):
        """
        Evaluate performance over a range of lift coefficients.
        """

        if cl_min <= 0 or cl_max <= cl_min:
            raise ValueError("Invalid lift coefficient range.")

        if points < 2:
            raise ValueError("At least two points are required.")

        cl_values = np.linspace(cl_min, cl_max, points)

        glide_ratios = np.zeros(points)
        velocities = np.zeros(points)
        sink_rates = np.zeros(points)

        for i, cl in enumerate(cl_values):

            result = self.calculate_equilibrium(cl)

            glide_ratios[i] = result["glide_ratio"]
            velocities[i] = result["velocity_mps"]
            sink_rates[i] = result["sink_rate_mps"]

        # Maximum L/D: best theoretical glide range per altitude lost
        best_glide_index = np.argmax(glide_ratios)

        # Minimum sink: lowest vertical descent speed
        minimum_sink_index = np.argmin(sink_rates)

        best_glide = self.calculate_equilibrium(
            cl_values[best_glide_index]
        )

        minimum_sink = self.calculate_equilibrium(
            cl_values[minimum_sink_index]
        )

        return {
            "cl_values": cl_values,
            "glide_ratios": glide_ratios,
            "velocities": velocities,
            "sink_rates": sink_rates,
            "best_glide": best_glide,
            "minimum_sink": minimum_sink
        }

    def calculate_range_and_endurance(
        self,
        release_height,
        best_glide,
        minimum_sink
    ):
        """
        Estimate idealised glide range and endurance.

        Assumptions:
        - Still air
        - Constant release height
        - Steady glide after launch transition
        - No ground or obstacle interference
        """

        if release_height <= 0:
            raise ValueError("Release height must be positive.")

        glide_range = (
            release_height * best_glide["glide_ratio"]
        )

        endurance = (
            release_height / minimum_sink["sink_rate_mps"]
        )

        return {
            "release_height_m": release_height,
            "theoretical_glide_range_m": glide_range,
            "theoretical_endurance_s": endurance
        }

    def display_results(self, analysis):

        best = analysis["best_glide"]
        minimum = analysis["minimum_sink"]

        print("\n" + "=" * 55)
        print("       RC GLIDER PERFORMANCE EVALUATION")
        print("=" * 55)

        print("\nBEST-GLIDE CONDITION")
        print("-" * 35)
        print(f"Lift coefficient       : {best['cl']:.4f}")
        print(f"Drag coefficient       : {best['cd']:.5f}")
        print(f"Maximum L/D            : {best['glide_ratio']:.4f}")
        print(f"Glide angle            : {best['glide_angle_deg']:.3f} deg")
        print(f"Best-glide speed       : {best['velocity_mps']:.3f} m/s")
        print(f"Sink rate              : {best['sink_rate_mps']:.4f} m/s")

        print("\nMINIMUM-SINK CONDITION")
        print("-" * 35)
        print(f"Lift coefficient       : {minimum['cl']:.4f}")
        print(f"Drag coefficient       : {minimum['cd']:.5f}")
        print(f"Flight speed           : {minimum['velocity_mps']:.3f} m/s")
        print(f"Minimum sink rate      : {minimum['sink_rate_mps']:.4f} m/s")

        print("\n" + "=" * 55)

    def plot_performance(self, analysis):

        cl_values = analysis["cl_values"]
        glide_ratios = analysis["glide_ratios"]
        velocities = analysis["velocities"]
        sink_rates = analysis["sink_rates"]

        best = analysis["best_glide"]
        minimum = analysis["minimum_sink"]

        output_directory = Path("results/plots")
        output_directory.mkdir(parents=True, exist_ok=True)

        # 1. Glide ratio against lift coefficient
        plt.figure(figsize=(8, 5))
        plt.plot(cl_values, glide_ratios, label="L/D")
        plt.scatter(
            best["cl"],
            best["glide_ratio"],
            label="Maximum L/D"
        )
        plt.xlabel("Lift Coefficient (CL)")
        plt.ylabel("Lift-to-Drag Ratio")
        plt.title("Glide Efficiency vs Lift Coefficient")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(output_directory / "glide_ratio_vs_cl.png")
        plt.close()

        # 2. Flight velocity against lift coefficient
        plt.figure(figsize=(8, 5))
        plt.plot(cl_values, velocities)
        plt.scatter(best["cl"], best["velocity_mps"])
        plt.xlabel("Lift Coefficient (CL)")
        plt.ylabel("Flight Velocity (m/s)")
        plt.title("Flight Velocity vs Lift Coefficient")
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(output_directory / "velocity_vs_cl.png")
        plt.close()

        # 3. Sink rate against lift coefficient
        plt.figure(figsize=(8, 5))
        plt.plot(cl_values, sink_rates, label="Sink rate")
        plt.scatter(
            minimum["cl"],
            minimum["sink_rate_mps"],
            label="Minimum sink"
        )
        plt.xlabel("Lift Coefficient (CL)")
        plt.ylabel("Sink Rate (m/s)")
        plt.title("Sink Rate vs Lift Coefficient")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(output_directory / "sink_rate_vs_cl.png")
        plt.close()

        print("\nPerformance plots saved successfully.")
        print(f"Output directory: {output_directory.resolve()}")
