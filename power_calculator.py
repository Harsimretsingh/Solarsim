import numpy as np
import solar_panel_orientation
import eclipse_detector
import config
from datetime import datetime


def calculate_power(dt, satellite_position_km):
    """
    Calculate power generation from solar panel at given time.
    
    Power formula: P = I_sun × A × η × max(0, cos(θ))
    Where:
        I_sun = Solar irradiance (W/m²)
        A = Panel area (m²)
        η = Panel efficiency
        θ = Incidence angle between panel normal and sun direction
    
    Power is zero during eclipse.
    
    Args:
        dt: datetime object
        satellite_position_km: Satellite position vector in km [x, y, z]
        
    Returns:
        float: Power generation in Watts
    """
    # Check if in eclipse first (fast rejection)
    if eclipse_detector.is_in_eclipse(dt, satellite_position_km):
        return 0.0
    
    # Get incidence angle
    incidence_angle = solar_panel_orientation.get_incidence_angle(dt, satellite_position_km)
    
    # Calculate cosine of incidence angle (clamped to [0, 1])
    cos_incidence = np.cos(incidence_angle)
    cos_incidence = max(0.0, cos_incidence)  # No negative power
    
    # Power calculation
    power = (config.SOLAR_IRRADIANCE_W_PER_M2 * 
             config.PANEL_AREA_M2 * 
             config.PANEL_EFFICIENCY * 
             cos_incidence)
    
    return power


def calculate_power_with_details(dt, satellite_position_km):
    """
    Calculate power generation with detailed information.
    
    Args:
        dt: datetime object
        satellite_position_km: Satellite position vector in km [x, y, z]
        
    Returns:
        dict: Dictionary with power and detailed information
    """
    in_eclipse = eclipse_detector.is_in_eclipse(dt, satellite_position_km)
    incidence_angle = solar_panel_orientation.get_incidence_angle(dt, satellite_position_km)
    cos_incidence = max(0.0, np.cos(incidence_angle))
    
    if in_eclipse:
        power = 0.0
    else:
        power = (config.SOLAR_IRRADIANCE_W_PER_M2 * 
                 config.PANEL_AREA_M2 * 
                 config.PANEL_EFFICIENCY * 
                 cos_incidence)
    
    return {
        'timestamp': dt,
        'power_watts': power,
        'in_eclipse': in_eclipse,
        'incidence_angle_deg': np.degrees(incidence_angle),
        'cos_incidence': cos_incidence
    }

