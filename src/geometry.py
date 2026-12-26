
class GliderGeometry:
    """
    Defines the reconstructed geometry and basic mass properties
    of the lightweight RC glider.

    Geometry assumption:
    The main wing is rectangular with constant chord and zero dihedral.
    All dimensions are in SI units.
    """

    GRAVITY = 9.81  # m/s^2

    def __init__(
        self,
        wingspan=1.20,
        chord=0.15,
        mass=0.150,
        fuselage_length=0.75,
        dihedral=0.0
    ):

        # Validate physical inputs
        if wingspan <= 0:
            raise ValueError("Wingspan must be positive.")

        if chord <= 0:
            raise ValueError("Wing chord must be positive.")

        if mass <= 0:
            raise ValueError("Aircraft mass must be positive.")

        if fuselage_length <= 0:
            raise ValueError("Fuselage length must be positive.")

        if not 0 <= dihedral < 90:
            raise ValueError("Dihedral must be between 0 and 90 degrees.")

        self.wingspan = wingspan
        self.chord = chord
        self.mass = mass
        self.fuselage_length = fuselage_length
        self.dihedral = dihedral

    @property
    def wing_area(self):
        """Rectangular wing reference area (m^2)."""
        return self.wingspan * self.chord

    @property
    def aspect_ratio(self):
        """Geometric wing aspect ratio."""
        return self.wingspan**2 / self.wing_area

    @property
    def mean_aerodynamic_chord(self):
        """
        Mean aerodynamic chord for a rectangular wing.
        """
        return self.chord

    @property
    def weight(self):
        """Aircraft weight (N)."""
        return self.mass * self.GRAVITY

    @property
    def wing_loading(self):
        """Wing loading (N/m^2)."""
        return self.weight / self.wing_area

    @property
    def mass_loading(self):
        """Mass per unit wing area (kg/m^2)."""
        return self.mass / self.wing_area

    def display_parameters(self):
        """Display the main reconstructed aircraft parameters."""

        print("\n" + "=" * 40)
        print("       RC GLIDER GEOMETRY")
        print("=" * 40)

        print(f"Wingspan             : {self.wingspan:.3f} m")
        print(f"Mean chord           : {self.chord:.3f} m")
        print(f"Wing area            : {self.wing_area:.4f} m^2")
        print(f"Aspect ratio         : {self.aspect_ratio:.2f}")
        print(f"Mean aerodynamic chord: {self.mean_aerodynamic_chord:.3f} m")

        print(f"Fuselage length      : {self.fuselage_length:.3f} m")
        print(f"Dihedral             : {self.dihedral:.2f} deg")

        print("-" * 40)

        print(f"Aircraft mass        : {self.mass:.3f} kg")
        print(f"Aircraft weight      : {self.weight:.4f} N")
        print(f"Wing loading         : {self.wing_loading:.3f} N/m^2")
        print(f"Mass loading         : {self.mass_loading:.3f} kg/m^2")

        print("=" * 40 + "\n")
