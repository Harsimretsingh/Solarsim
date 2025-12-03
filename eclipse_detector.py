import numpy as np
import orbit_propagator
import sun_position
from datetime import datetime
import config


def is_in_eclipse(dt, satellite_position_km):
    """
    Check if satellite is in Earth's shadow (umbra).
    
    Uses geometric method: check if Earth blocks the line of sight from satellite to Sun.
    Based on the standard eclipse detection algorithm.
    
    Reference: "Orbital Mechanics for Engineering Students" by Curtis 
    
    Args:
        dt: datetime object
        satellite_position_km: Satellite position vector in km [x, y, z]
        
    Returns:
        bool: True if satellite is in eclipse
    """
    # Get Sun position (relative to Earth center, in ECI frame)
    sun_position_eci = sun_position.get_sun_position_eci(dt)
    
    # Vector from Earth center to satellite (ECI origin is at Earth center)
    earth_to_sat = satellite_position_km
    sat_distance = np.linalg.norm(earth_to_sat)
    
    if sat_distance < config.EARTH_RADIUS_KM:
        return True  # Satellite is inside Earth 
    
    # Vector from Earth center to Sun
    earth_to_sun = sun_position_eci
    sun_distance = np.linalg.norm(earth_to_sun)
    
    if sun_distance < 1e-6:
        return False  
    
    # Normalize vectors
    earth_to_sat_unit = earth_to_sat / sat_distance
    earth_to_sun_unit = earth_to_sun / sun_distance
    
    # Step 1: Is the satellite on the sun-facing side of Earth?
    cos_day_night = np.dot(earth_to_sat_unit, earth_to_sun_unit)
    
    # If satellite is on day side (cos > 0), it can see the Sun, so no eclipse
    if cos_day_night > 0:
        return False
    # Vector from satellite to Sun
    sat_to_sun = sun_position_eci - satellite_position_km
    sat_to_sun_length = np.linalg.norm(sat_to_sun)
    
    if sat_to_sun_length < 1e-6:
        return False
    
    sat_to_sun_unit = sat_to_sun / sat_to_sun_length
    # Step 2: Find the point on the sun-ward ray that is closest to Earth's center.
    t_closest = -np.dot(satellite_position_km, sat_to_sun_unit)
    
    # Calculate the distance from Earth center to the closest point on the infinite line
    closest_point_on_line = satellite_position_km + t_closest * sat_to_sun_unit
    min_distance_to_line = np.linalg.norm(closest_point_on_line)
    
    # Step 3: Check if Earth's sphere intersects the line segment (umbra detection).    
    if min_distance_to_line < config.EARTH_RADIUS_KM:
        # The infinite line intersects Earth. Check if the intersection is on our segment.
        if 0 <= t_closest <= sat_to_sun_length:
            # The closest point is on the segment, so the segment intersects Earth
            return True
    
    return False

def get_eclipse_status(dt, satellite_position_km):
    """
    Get detailed eclipse status.
    
    Args:
        dt: datetime object
        satellite_position_km: Satellite position vector in km [x, y, z]
        
    Returns:
        dict: Dictionary with eclipse information with timestamp and in_eclipse boolean
    """
    in_eclipse = is_in_eclipse(dt, satellite_position_km)
    
    return {
        'in_eclipse': in_eclipse,
        'timestamp': dt
    }

