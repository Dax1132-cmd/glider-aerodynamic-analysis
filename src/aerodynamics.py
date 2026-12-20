import numpy as np


class Aerodynamics:

    def __init__(
        self,
        geometry,
        air_density=1.225,
        velocity=5.0,
        cd0=0.025,
        oswald_efficiency=0.85
    ):

        self.geometry = geometry
        self.rho = air_density
        self.velocity = velocity
        self.cd0 = cd0
        self.e = oswald_efficiency

    @property
    def dynamic_pressure(self):

        return 0.5 * self.rho * self.velocity**2

    def calculate_lift_coefficient(self, lift):

        return lift / (
            self.dynamic_pressure * self.geometry.wing_area
        )

    def calculate_lift(self, cl):

        return (
            self.dynamic_pressure
            * self.geometry.wing_area
            * cl
        )

    def calculate_drag_coefficient(self, cl):

        induced_drag = (
            cl**2
            / (
                np.pi
                * self.e
                * self.geometry.aspect_ratio
            )
        )

        return self.cd0 + induced_drag

    def calculate_drag(self, cl):

        cd = self.calculate_drag_coefficient(cl)

        return (
            self.dynamic_pressure
            * self.geometry.wing_area
            * cd
        )

    def calculate_glide_ratio(self, cl):

        cd = self.calculate_drag_coefficient(cl)

        return cl / cd

    def display_results(self, cl):

        lift = self.calculate_lift(cl)

        cd = self.calculate_drag_coefficient(cl)

        drag = self.calculate_drag(cl)

        glide_ratio = self.calculate_glide_ratio(cl)

        print("\n===== AERODYNAMIC RESULTS =====")

        print(f"Velocity       : {self.velocity:.2f} m/s")
        print(f"Dynamic Pressure: {self.dynamic_pressure:.3f} Pa")
        print(f"Lift Coefficient: {cl:.4f}")
        print(f"Lift            : {lift:.4f} N")
        print(f"Drag Coefficient: {cd:.5f}")
        print(f"Drag            : {drag:.4f} N")
        print(f"Glide Ratio     : {glide_ratio:.3f}")

        print("===============================\n")