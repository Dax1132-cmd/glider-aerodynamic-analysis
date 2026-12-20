from src.geometry import GliderGeometry
from src.aerodynamics import Aerodynamics


print("GLIDER OPTIMIZATION PROJECT")

# Baseline geometry
glider = GliderGeometry()

glider.display_parameters()


# Aerodynamic model
aero = Aerodynamics(
    geometry=glider,
    velocity=5.0
)

# Example lift coefficient
cl = 0.5

aero.display_results(cl)

from src.performance import GlidePerformance

# Steady glide performance

performance = GlidePerformance(glider, aero)

performance.display_results(cl=0.8)


# Analyze performance over a range of lift coefficients

cl_values, glide_ratios, velocities, sink_rates = (
    performance.analyze_cl_range(
        cl_min=0.2,
        cl_max=1.4,
        points=100
    )
)

performance = GlidePerformance(glider, aero)

performance.plot_performance(
    cl_values,
    glide_ratios,
    velocities,
    sink_rates
)