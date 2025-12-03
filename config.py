
from datetime import datetime, timedelta, timezone
# Contains default parameters for orbit, Solar panel, and simulation settings.

# Earth constants
EARTH_RADIUS_KM = 6378.137  # km
EARTH_MU = 3.986004418e5  # km^3/s^2 (standard gravitational parameter)

# Solar constants
SOLAR_IRRADIANCE_W_PER_M2 = 1367.0  # W/m² (solar constant)

# Orbit parameters (default: Low Earth Orbit)
ORBIT_ALTITUDE_KM = 600.0  # Altitude above Earth surface in km
ORBIT_INCLINATION_DEG = 56.6  # degrees 
ORBIT_ECCENTRICITY = 0.001  # Circular orbit
ORBIT_RAAN_DEG = 0.0  # Right Ascension of Ascending Node (degrees)
ORBIT_ARG_PERIGEE_DEG = 0.0  # Argument of perigee (degrees)
ORBIT_TRUE_ANOMALY_DEG = 0.0  # True anomaly at epoch (degrees)

# Panel parameters
PANEL_AREA_M2 = 1.0  # m²
PANEL_EFFICIENCY = 0.3  # 30% efficiency (typical for space solar cells)

# Simulation parameters
SIM_START_TIME = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)  # Start date/time (UTC)
SIM_DURATION_HOURS = 24.0  # Duration in hours
SIM_TIME_STEP_SECONDS = 60.0  # Time step in seconds

