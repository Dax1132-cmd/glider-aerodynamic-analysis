import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path


class GlidePerformance:

    def __init__(self, geometry, aerodynamics):

        self.geometry = geometry
        self.aero = aerodynamics

    def calculate_equilibrium(self, cl):

        if cl <= 0:
            raise ValueError("Lift coefficient must be greater than zero.")

        weight = self.geometry.weight
        wing_area = self.geometry.wing_area
        air_density = self.aero.rho

        cd = self.aero.calculate_drag_coefficient(cl)

        # Calculate glide angle (radians)
        gamma = np.arctan(cd / cl)

        # Calculate required dynamic pressure
        dynamic_pressure = (
            weight * np.cos(gamma) / (wing_area * cl)
        )

        # Calculate steady-glide velocity
        velocity = np.sqrt(2 * dynamic_pressure / air_density)

        # Calculate sink rate
        sink_rate = velocity * np.sin(gamma)

        # Calculate horizontal speed
        horizontal_speed = velocity * np.cos(gamma)

        # Calculate glide ratio
        glide_ratio = cl / cd

        return {
            "cl": cl,
            "cd": cd,
            "glide_angle": np.degrees(gamma),
            "velocity": velocity,
            "sink_rate": sink_rate,
            "horizontal_speed": horizontal_speed,
            "glide_ratio": glide_ratio
        }

    def display_results(self, cl):

        results = self.calculate_equilibrium(cl)

        print("\n===== STEADY GLIDE PERFORMANCE =====")

        for parameter, value in results.items():
            print(f"{parameter:<20}: {value:.4f}")

        print("====================================\n")

    def analyze_cl_range(self, cl_min=0.2, cl_max=1.4, points=100):

        if cl_min <= 0 or cl_max <= cl_min:
            raise ValueError("Invalid CL range.")

        if points < 2:
            raise ValueError("At least two points are required.")

        cl_values = np.linspace(cl_min, cl_max, points)

        glide_ratios = []
        velocities = []
        sink_rates = []

        for cl in cl_values:

            results = self.calculate_equilibrium(cl)

            glide_ratios.append(results["glide_ratio"])
            velocities.append(results["velocity"])
            sink_rates.append(results["sink_rate"])

        best_index = np.argmax(glide_ratios)

        print("\n===== GLIDE PERFORMANCE ANALYSIS =====")
        print(f"CL range              : {cl_min:.2f} to {cl_max:.2f}")
        print(f"Maximum glide ratio   : {glide_ratios[best_index]:.4f}")
        print(f"Optimal CL            : {cl_values[best_index]:.4f}")
        print(f"Velocity at optimum   : {velocities[best_index]:.4f} m/s")
        print(f"Sink rate at optimum  : {sink_rates[best_index]:.4f} m/s")
        print("======================================\n")

        return cl_values, glide_ratios, velocities, sink_rates

    def plot_performance(self, cl_values, glide_ratios,
                         velocities, sink_rates):

        # Find the maximum glide ratio
        best_index = np.argmax(glide_ratios)
        optimal_cl = cl_values[best_index]
        maximum_glide_ratio = glide_ratios[best_index]

        # Ensure the output directory exists
        output_directory = Path("results/plots")
        output_directory.mkdir(parents=True, exist_ok=True)

        # Plot 1: Glide Ratio vs CL
        plt.figure(figsize=(8, 5))
        plt.plot(cl_values, glide_ratios, label="Glide Ratio")
        plt.scatter(
            optimal_cl,
            maximum_glide_ratio,
            label="Maximum Glide Ratio"
        )

        plt.xlabel("Lift Coefficient (CL)")
        plt.ylabel("Glide Ratio (L/D)")
        plt.title("Glide Ratio vs Lift Coefficient")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(output_directory / "glide_ratio_vs_cl.png")
        plt.show()
        plt.close()

        # Plot 2: Velocity vs CL
        plt.figure(figsize=(8, 5))
        plt.plot(cl_values, velocities)

        plt.xlabel("Lift Coefficient (CL)")
        plt.ylabel("Velocity (m/s)")
        plt.title("Steady Glide Velocity vs Lift Coefficient")
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(output_directory / "velocity_vs_cl.png")
        plt.show()
        plt.close()

        # Plot 3: Sink Rate vs CL
        plt.figure(figsize=(8, 5))
        plt.plot(cl_values, sink_rates)

        plt.xlabel("Lift Coefficient (CL)")
        plt.ylabel("Sink Rate (m/s)")
        plt.title("Sink Rate vs Lift Coefficient")
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(output_directory / "sink_rate_vs_cl.png")
        plt.show()
        plt.close()

        print("\nPerformance plots saved successfully!")
        print(f"Location: {output_directory.resolve()}")