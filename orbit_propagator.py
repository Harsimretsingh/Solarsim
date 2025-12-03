import numpy as np
from poliastro.bodies import Earth
from poliastro.twobody import Orbit
from astropy import units as u
from astropy.time import Time
import config


def create_orbit_from_config():
    """
    Create an Orbit object from configuration parameters.
    
    Returns:
        Orbit: poliastro Orbit object
    """
    # Calculate semi-major axis from altitude
    altitude_km = config.ORBIT_ALTITUDE_KM
    a = (config.EARTH_RADIUS_KM + altitude_km) * u.km  # Semi-major axis
    
    # Convert angles to radians
    inc = config.ORBIT_INCLINATION_DEG * u.deg
    raan = config.ORBIT_RAAN_DEG * u.deg
    argp = config.ORBIT_ARG_PERIGEE_DEG * u.deg
    nu = config.ORBIT_TRUE_ANOMALY_DEG * u.deg
    
    # Create Poliastro orbit using classical orbital elements
    orbit = Orbit.from_classical(
        Earth,
        a=a,
        ecc=config.ORBIT_ECCENTRICITY * u.dimensionless_unscaled,
        inc=inc,
        raan=raan,
        argp=argp,
        nu=nu
    )
    
    return orbit


def propagate_orbit(orbit, time_delta_seconds):
    """
    Propagate orbit forward in time using the basic propagation method in poliastro.
    Args:
        orbit: poliastro Orbit object
        time_delta_seconds: Time step in seconds
        
    Returns:
        Orbit: Propagated orbit at new time

    """
    time_delta = time_delta_seconds * u.s
    new_orbit = orbit.propagate(time_delta)
    return new_orbit


def get_satellite_position(orbit):
    """
    Get satellite position vector in ECI (Earth-Centered Inertial) frame.
    
    Args:
        orbit: poliastro Orbit object
        
    Returns:
        np.ndarray: Position vector in km [x, y, z]
    """
    r = orbit.r
    return r.to(u.km).value


def get_satellite_velocity(orbit):
    """
    Get satellite velocity vector in ECI frame.
    
    Args:
        orbit: poliastro Orbit object
        
    Returns:
        np.ndarray: Velocity vector in km/s [vx, vy, vz]
    """
    v = orbit.v
    return v.to(u.km / u.s).value


def get_orbit_period(orbit):
    """
    Calculate orbital period.
    
    Args:
        orbit: poliastro Orbit object
        
    Returns:
        float: Period in seconds
    """
    period = orbit.period
    return period.to(u.s).value


def get_nadir_vector(position_km):
    """
    Calculate nadir vector (direction from satellite to Earth center).
    
    Args:
        position_km: Satellite position vector in km [x, y, z]
        
    Returns:
        np.ndarray: Normalized nadir vector
    """
    # Nadir is opposite to position vector (towards Earth center)
    nadir = -position_km
    # Normalize
    nadir_norm = np.linalg.norm(nadir)
    if nadir_norm > 0:
        return nadir / nadir_norm
    else:
        return np.array([0, 0, 1])  # Default if at origin

