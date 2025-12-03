import numpy as np
import datetime
import orbit_propagator

def generate_report(results, params, orbit):
    """
    Args:
        results: List of result dictionaries from simulation
        params: Dictionary with simulation parameters.
            - 'altitude': Altitude in km
            - 'inclination': Inclination in degrees
            - 'eccentricity': Eccentricity
            - 'raan': RAAN in degrees
            - 'argp': Argument of perigee in degrees
            - 'nu': True anomaly in degrees
            - 'duration': Simulation duration in hours
            - 'timestep': Time step in seconds
        Orbit:  poliastro Orbit object representing the satellite orbit
    Returns:
        Text file with statistics report
        and a dictionary with statistics.
    """    
    powers = [r['power_watts'] for r in results] # power in watts
    timestep_hours = params['timestep'] / 3600.0
    simulation_duration_hours = params['duration']
    
    # Power generations calculations    
    total_energy_wh = sum(p * timestep_hours for p in powers)
    total_energy_kwh = total_energy_wh / 1000.0
    avg_power = np.mean(powers)
    max_power = max(powers)
    min_power = min(powers)
    
    # Eclipse statistics i.e. how much time was spent in eclipse vs sunlit in the total simulation
    eclipse_count = sum(1 for r in results if r['in_eclipse'])
    eclipse_percentage = 100.0 * eclipse_count / len(results)
    sunlit_percentage = 100.0 - eclipse_percentage
    
    # Orbit parameters calculations
    # Initialize orbit statistics
    orbit_period_hours = 0
    orbit_period_minutes = 0
    orbit_period_seconds = 0
    num_orbits = 0
    avg_power_per_orbit = 0
    energy_per_orbit_wh = 0
    # Get orbit period
    orbit_period_seconds = orbit_propagator.get_orbit_period(orbit)
    orbit_period_hours = orbit_period_seconds / 3600.0    
    orbit_period_minutes = orbit_period_seconds / 60.0
            
    # Number of orbits completed
    simulation_duration_hours = params['duration']
    num_orbits = simulation_duration_hours / orbit_period_hours
            
    # Average power per orbit
    energy_per_orbit_wh = total_energy_wh / num_orbits if num_orbits > 0 else 0
    avg_power_per_orbit = energy_per_orbit_wh / orbit_period_hours if orbit_period_hours > 0 else 0
        

    stats = {
        'total_energy_wh': total_energy_wh,
        'total_energy_kwh': total_energy_kwh,
        'avg_power': avg_power,
        'max_power': max_power,
        'min_power': min_power,
        'orbit_period_hours': orbit_period_hours,
        'orbit_period_minutes': orbit_period_minutes,
        'orbit_period_seconds': orbit_period_seconds,
        'num_orbits': num_orbits,
        'avg_power_per_orbit': avg_power_per_orbit,
        'eclipse_percentage': eclipse_percentage,
        'sunlit_percentage': sunlit_percentage,
        'simulation_duration_hours': simulation_duration_hours,
        'time_step_seconds': params['timestep'],
        'total_time_steps': len(results)
    }
    
    lines = [
        "=" * 60,
        "SIMULATION STATISTICS REPORT",
        "=" * 60,
        "",
        "--- Power Generation ---",
        f"Total Energy Generated:     {stats['total_energy_wh']:.2f} Wh ({stats['total_energy_kwh']:.4f} kWh)",
        f"Average Power:              {stats['avg_power']:.2f} W",
        f"Maximum Power:              {stats['max_power']:.2f} W",
        f"Minimum Power:              {stats['min_power']:.2f} W",
        "",
        "--- Orbit Information ---",
    ]
    lines.extend([
        f"Orbit Period:               {stats['orbit_period_hours']:.4f} hours ({stats['orbit_period_minutes']:.2f} minutes)",
        f"Total Orbits completed during the simulation :   {stats['num_orbits']:.3f}",
        f"Average Power per Orbit (Overall):    {stats['avg_power_per_orbit']:.2f} W",
        ])
    lines.extend([
        "",
        "--- Simulation Details ---",
        f"Simulation Duration:        {stats['simulation_duration_hours']:.2f} hours",
        f"Time Step:                  {stats['time_step_seconds']:.1f} seconds",
        f"Total Time Steps:           {stats['total_time_steps']}",
        "",
        "--- Eclipse Information ---",
        f"Percentage Time in Eclipse (Entire simulation ):            {stats['eclipse_percentage']:.2f}%",
        f"Percentage Sunlit Time (Entire  Simulation):                {stats['sunlit_percentage']:.2f}%",
        "",
        "=" * 60,
    ])

    report_string = "\n".join(lines)
    stats['report_string'] = report_string

    
    with open('./saved_results/simulation_statistics.txt', 'w') as f:
        f.write(report_string)
        f.write("\n\n")
        print(f"Statistics report saved to: {'./saved_results/simulation_statistics.txt'}")
    
    return stats
