
import os
from datetime import datetime, timezone
import config, orbit_propagator, simulate, visualize


# Edit these parameters to get the desired simulation
config.ORBIT_ALTITUDE_KM = 500.0
config.ORBIT_INCLINATION_DEG = 51.6
config.ORBIT_ECCENTRICITY = 0.0005
config.ORBIT_RAAN_DEG = 0.0 
config.ORBIT_ARG_PERIGEE_DEG = 0.0
config.ORBIT_TRUE_ANOMALY_DEG = 0.0    
config.PANEL_AREA_M2 = 2.0
config.PANEL_EFFICIENCY = 0.28
START = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
DURATION_HOURS = 2.0
TIMESTEP_S = 60.0
OUT = os.path.join(os.getcwd(), 'saved_results')

os.makedirs(OUT, exist_ok=True)
orbit = orbit_propagator.create_orbit_from_config()
results = simulate.run_simulation(orbit=orbit, start_time=START, duration_hours=DURATION_HOURS, time_step_seconds=TIMESTEP_S)
visualize.export_to_csv(results, os.path.join(OUT, 'simulation_results.csv'))
visualize.export_power_time_to_csv(results, filename=os.path.join(OUT, 'power_generation_time.csv'))
visualize.plot_power_vs_time(results, save_path=os.path.join(OUT, 'power_vs_time.png'))
visualize.plot_incidence_angle(results, save_path=os.path.join(OUT, 'incidence_angle.png'))
print('Finished. Results saved to', OUT )
