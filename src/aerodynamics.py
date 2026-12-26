
import numpy as np


class Aerodynamics:
    """
    Simplified aerodynamic model for the reconstructed RC glider.

    Uses a parabolic drag polar:

        CD = CD0 + CDi

        CDi = CL^2 / (pi * e * AR)

    This is an analytical approximation, separate from XFLR5 results.
    """

    def __init__(
        self,
        geometry,
        air_density=1.225,
        velocity=5.0,
        cd0=0.025,
        oswald_efficiency=0.85,
        kinematic_viscosity=1.5e-5
    ):

        # Validate physical inputs
        if air_density <= 0:
            raise ValueError("Air density must be positive.")

        if velocity <= 0:
            raise ValueError("Velocity must be positive.")

        if cd0 <= 0:
            raise ValueError("Zero-lift drag coefficient must be positive.")

        if not 0 < oswald_efficiency <= 1:
            raise ValueError("Oswald efficiency must be between 0 and 1.")

        if kinematic_viscosity <= 0:
            raise ValueError("Kinematic viscosity must be positive.")

        self.geometry = geometry
        self.rho = air_density
        self.velocity = velocity
        self.cd0 = cd0
        self.e = oswald_efficiency
        self.nu = kinematic_viscosity

    @property
    def dynamic_pressure(self):
        """Dynamic pressure (Pa)."""
        return 0.5 * self.rho * self.velocity**2

    @property
    def induced_drag_factor(self):
        """Induced drag factor k = 1/(pi*e*AR)."""
        return (
            1.0
            / (
                np.pi
                * self.e
                * self.geometry.aspect_ratio
            )
        )

    @property
    def reynolds_number(self):
        """
        Reynolds number based on mean aerodynamic chord.

        Re = V*c/nu
        """
        return (
            self.velocity
            * self.geometry.mean_aerodynamic_chord
            / self.nu
        )

    def calculate_lift_coefficient(self, lift):
        """Calculate lift coefficient from lift force (N)."""

        if lift < 0:
            raise ValueError("Lift must not be negative.")

        return lift / (
            self.dynamic_pressure
            * self.geometry.wing_area
        )

    def calculate_lift(self, cl):
        """Calculate aerodynamic lift force (N)."""

        if cl < 0:
            raise ValueError("Lift coefficient must not be negative.")

        return (
            self.dynamic_pressure
            * self.geometry.wing_area
            * cl
        )

    def calculate_induced_drag_coefficient(self, cl):
        """Calculate induced drag coefficient."""

        if cl < 0:
            raise ValueError("Lift coefficient must not be negative.")

        return self.induced_drag_factor * cl**2

    def calculate_drag_coefficient(self, cl):
        """Calculate total drag coefficient."""

        induced_drag = (
            self.calculate_induced_drag_coefficient(cl)
        )

        return self.cd0 + induced_drag

    def calculate_drag(self, cl):
        """Calculate aerodynamic drag force (N)."""

        cd = self.calculate_drag_coefficient(cl)

        return (
            self.dynamic_pressure
            * self.geometry.wing_area
            * cd
        )

    def calculate_glide_ratio(self, cl):
        """Calculate lift-to-drag ratio."""

        cd = self.calculate_drag_coefficient(cl)

        return cl / cd

    def display_results(self, cl):

        lift = self.calculate_lift(cl)

        induced_cd = (
            self.calculate_induced_drag_coefficient(cl)
        )

        total_cd = self.calculate_drag_coefficient(cl)

        drag = self.calculate_drag(cl)

        glide_ratio = self.calculate_glide_ratio(cl)

        print("\n" + "=" * 42)
        print("       AERODYNAMIC ANALYSIS")
        print("=" * 42)

        print(f"Flight velocity       : {self.velocity:.3f} m/s")
        print(f"Air density           : {self.rho:.3f} kg/m^3")
        print(f"Dynamic pressure      : {self.dynamic_pressure:.3f} Pa")
        print(f"Reynolds number       : {self.reynolds_number:.0f}")

        print("-" * 42)

        print(f"Lift coefficient      : {cl:.5f}")
        print(f"Lift force            : {lift:.5f} N")

        print("-" * 42)

        print(f"Zero-lift drag coeff. : {self.cd0:.5f}")
        print(f"Induced drag coeff.   : {induced_cd:.5f}")
        print(f"Total drag coeff.     : {total_cd:.5f}")
        print(f"Drag force            : {drag:.5f} N")

        print("-" * 42)

        print(f"Lift-to-drag ratio    : {glide_ratio:.4f}")

        print("=" * 42 + "\n")
