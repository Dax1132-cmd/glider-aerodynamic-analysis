class GliderGeometry:

    def __init__(
        self,
        wingspan=1.2,
        chord=0.15,
        mass=0.150,
        fuselage_length=0.75,
        dihedral=0.0
    ):

        self.wingspan = wingspan
        self.chord = chord
        self.mass = mass
        self.fuselage_length = fuselage_length
        self.dihedral = dihedral

    @property
    def wing_area(self):
        return self.wingspan * self.chord

    @property
    def aspect_ratio(self):
        return self.wingspan**2 / self.wing_area

    @property
    def weight(self):
        return self.mass * 9.81

    @property
    def wing_loading(self):
        return self.weight / self.wing_area

    def display_parameters(self):

        print("\n===== GLIDER GEOMETRY =====")

        print(f"Wingspan       : {self.wingspan:.3f} m")
        print(f"Chord          : {self.chord:.3f} m")
        print(f"Wing Area      : {self.wing_area:.4f} m²")
        print(f"Aspect Ratio   : {self.aspect_ratio:.2f}")
        print(f"Mass           : {self.mass:.3f} kg")
        print(f"Weight         : {self.weight:.3f} N")
        print(f"Wing Loading   : {self.wing_loading:.3f} N/m²")

        print("===========================\n")