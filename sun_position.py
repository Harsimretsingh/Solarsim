from skyfield.api import load, Topos
from skyfield.positionlib import ICRF
import numpy as np
from datetime import datetime
import config

def _get_ephemeris():
    """Load ephemeris data"""
    global _ephemeris, _ts
    _ephemeris = load('de421.bsp')
    _ts = load.timescale()
    return _ephemeris, _ts


def get_sun_position_eci(dt):
    """
    Get Sun's position vector in ECI frame at given datetime.
    
    Args:
        dt: datetime object
        
    Returns:
        np.ndarray: Sun position vector in km [x, y, z]
    """
    eph, ts = _get_ephemeris()
    
    # Convert datetime to skyfield time
    t = ts.from_datetime(dt)
    
    # Get Sun and Earth positions
    sun = eph['sun']
    earth = eph['earth']
    
    # Calculate Sun position relative to Earth center (in ECI)
    astrometric = earth.at(t).observe(sun)
    position_au = astrometric.position.au  
    # convert AU to km
    AU_TO_KM = 149597870.7 # 1 AU in km
    position_km = np.array(position_au) * AU_TO_KM
    
    return position_km


def get_sun_direction_vector(dt, satellite_position_km):
    """
    Get unit vector pointing from satellite to Sun.
    
    Args:
        dt: datetime object
        satellite_position_km: Satellite position in km [x, y, z]
        
    Returns:
        np.ndarray: Normalized Sun direction vector
    """
    sun_position_km = get_sun_position_eci(dt)
    
    # Vector from satellite to Sun
    sun_direction = sun_position_km - satellite_position_km
    
    # Normalize
    sun_direction_norm = np.linalg.norm(sun_direction)
    if sun_direction_norm > 0:
        return sun_direction / sun_direction_norm
    else:
        return np.array([1, 0, 0])  