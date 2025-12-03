
import numpy as np
from datetime import datetime, timedelta, timezone
import orbit_propagator
import power_calculator
import config
from statistics import generate_report


def _ensure_timezone_aware(dt):
    """Ensure datetime is timezone-aware. If naive, assume UTC."""
    if dt is not None and dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def run_simulation(orbit=None, start_time=None, duration_hours=None, time_step_seconds=None):
    """
    Run the solar panel power generation simulation.
    
    Args:
        orbit: poliastro Orbit object (if None, uses config defaults)
        start_time: datetime object (if None, uses config default)
        duration_hours: float (if None, uses config default)
        time_step_seconds: float (if None, uses config default)
        
    Returns:
        list: List of dictionaries with simulation results

    """
    # If no parameters provided, use defaults from config
    if orbit is None:
        orbit = orbit_propagator.create_orbit_from_config()
    if start_time is None:
        start_time = config.SIM_START_TIME
    else:
        start_time = _ensure_timezone_aware(start_time)
    if duration_hours is None:
        duration_hours = config.SIM_DURATION_HOURS
    if time_step_seconds is None:
        time_step_seconds = config.SIM_TIME_STEP_SECONDS
    
    # Initialize results list
    results = []
    
    # Calculate time steps
    current_time = start_time
    end_time = start_time + timedelta(hours=duration_hours)
    time_step = timedelta(seconds=time_step_seconds)
    
    # Current orbit state
    current_orbit = orbit
    
    print(f"Starting simulation...")
    print(f"  Start time: {start_time}")
    print(f"  Duration: {duration_hours} hours")
    print(f"  Time step: {time_step_seconds} seconds")
    print(f"  Orbit altitude: {config.ORBIT_ALTITUDE_KM} km")
    
    step_count = 0
    while current_time <= end_time:
        # Get satellite position
        satellite_position = orbit_propagator.get_satellite_position(current_orbit)
        
        # Calculate power
        power_result = power_calculator.calculate_power_with_details(
            current_time, satellite_position
        )
        
        # Add position information to result
        power_result['position_km'] = satellite_position.tolist()
        power_result['altitude_km'] = np.linalg.norm(satellite_position) - config.EARTH_RADIUS_KM
        
        results.append(power_result)
        
        # Propagate orbit for next step
        current_orbit = orbit_propagator.propagate_orbit(current_orbit, time_step_seconds)
        current_time += time_step
        step_count += 1
        
        # Progress indicator
        if step_count % 100 == 0:
            print(f"  Processed {step_count} time steps...")
    
    print(f"Simulation complete. Processed {step_count} time steps.")

    # Initialize parameters for report
    params = {
        'altitude': config.ORBIT_ALTITUDE_KM,
        'inclination': config.ORBIT_INCLINATION_DEG,
        'eccentricity': config.ORBIT_ECCENTRICITY,
        'raan': config.ORBIT_RAAN_DEG,
        'argp': config.ORBIT_ARG_PERIGEE_DEG,
        'nu': config.ORBIT_TRUE_ANOMALY_DEG,
        'start_time': start_time,
        'duration': duration_hours,
        'timestep': time_step_seconds
    }
    # Generate statistics report
    report = generate_report(results, params, orbit)

    return results 


if __name__ == "__main__":
    # Run simulation with default parameters
    results = run_simulation()
    # Print summary statistics so as to very if it ran correctly
    # Tests can be added later
    if results:
        powers = [r['power_watts'] for r in results]
        total_energy = sum(p * config.SIM_TIME_STEP_SECONDS / 3600.0 for p in powers)  # Wh
        avg_power = np.mean(powers)
        max_power = max(powers)
        min_power = min(powers)
        
        print("\n=== Simulation Summary ===")
        eclipse_count = sum(1 for r in results if r['in_eclipse'])
        eclipse_percentage = 100.0 * eclipse_count / len(results)
        print(f"Eclipse time: {eclipse_percentage:.1f}%")

