import numpy as np
import orbit_propagator
import sun_position      
from datetime import datetime


def get_panel_normal_vector(satellite_position_km):
    """
    Calculate Solar panel normal vector (opposite to nadir, pointing away from Earth).
    
    Args:
        satellite_position_km: Satellite position vector in km [x, y, z]
        
    Returns:
        np.ndarray: Normalized panel normal vector (anti-nadir)
    """
    nadir = orbit_propagator.get_nadir_vector(satellite_position_km)
    # Panel normal is opposite to nadir
    panel_normal = -nadir

    return panel_normal


def get_incidence_angle(dt, satellite_position_km):
    """
    Calculate angle between solar panel normal and Sun direction.
    
    Args:
        dt: datetime object
        satellite_position_km: Satellite position vector in km [x, y, z]
        
    Returns:
        float: Incidence angle in radians (0 = panel facing sun, π/2 = edge-on)
    """
    panel_normal = get_panel_normal_vector(satellite_position_km)
    sun_direction = sun_position.get_sun_direction_vector(dt, satellite_position_km)

    cos_angle = np.clip(np.dot(panel_normal, sun_direction), -1.0, 1.0)
    
    angle = np.arccos(cos_angle)
    
    return angle


def is_panel_facing_sun(dt, satellite_position_km, max_angle_deg=90.0):
    """
    Check if panel is facing the Sun.
    
    Args:
        dt: datetime object
        satellite_position_km: Satellite position vector in km [x, y, z]
        max_angle_deg: Maximum acceptable angle in degrees (default 90)
        
    Returns:
        bool: True if panel is facing sun
    """
    angle_rad = get_incidence_angle(dt, satellite_position_km)
    angle_deg = np.degrees(angle_rad)
    return angle_deg <= max_angle_deg