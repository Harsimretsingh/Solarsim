
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
from datetime import datetime, timezone
import matplotlib.pyplot as plt
import numpy as np
import config, simulate, visualize

try:
    # poliastro imports deferred until needed so as to prevent crashes in gui
    from poliastro.bodies import Earth
    from poliastro.twobody import Orbit
    from astropy import units as u
except Exception:
    Earth = Orbit = u = None


class GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Solar Panel Power Calculator GUI")
        frm = ttk.Frame(root, padding=8)
        frm.pack(fill=tk.BOTH, expand=True)

        #inputs (altitude, inclination, panel area, efficiency, duration, timestep)
        self.entries = {}
        defaults = [
            ("Altitude (km)", 'ORBIT_ALTITUDE_KM'),
            ("Inclination (°)", 'ORBIT_INCLINATION_DEG'),
            ("Eccentricity", 'ORBIT_ECCENTRICITY'),
            ("RAAN (°)", 'ORBIT_RAAN_DEG'),
            ("Arg Perigee (°)", 'ORBIT_ARG_PERIGEE_DEG'),
            ("True Anomaly (°)", 'ORBIT_TRUE_ANOMALY_DEG'),
            ("Panel Area (m^2)", 'PANEL_AREA_M2'),
            ("Efficiency (0-1)", 'PANEL_EFFICIENCY'),
            ("Start UTC (YYYY-MM-DD HH:MM:SS)", None),
            ("Duration (hours)", 'SIM_DURATION_HOURS'),
            ("Timestep (s)", 'SIM_TIME_STEP_SECONDS'),
        ]

        for i, (label, key) in enumerate(defaults):
            ttk.Label(frm, text=label).grid(row=i, column=0, sticky=tk.W, pady=2)
            v = tk.StringVar()
            if key and hasattr(config, key):
                v.set(str(getattr(config, key)))
            elif label.startswith('Start'):
                v.set(str(config.SIM_START_TIME.strftime('%Y-%m-%d %H:%M:%S')))
            entry = ttk.Entry(frm, textvariable=v, width=22)
            entry.grid(row=i, column=1, sticky=(tk.W, tk.E), padx=6)
            self.entries[label] = v

        ttk.Label(frm, text="Output directory").grid(row=len(defaults), column=0, sticky=tk.W, pady=4)
        self.outdir = tk.StringVar(value=os.path.join(os.getcwd(), 'saved_results'))
        ttk.Entry(frm, textvariable=self.outdir, width=22).grid(row=len(defaults), column=1, sticky=(tk.W, tk.E), padx=6)
        ttk.Button(frm, text="Browse", command=self.browse).grid(row=len(defaults), column=2, padx=4)

        ttk.Button(frm, text="Run & Save", command=self.run).grid(row=len(defaults)+1, column=0, columnspan=3, pady=8, sticky=(tk.W, tk.E))

        self.status = ttk.Label(frm, text="Ready", foreground='gray')
        self.status.grid(row=len(defaults)+2, column=0, columnspan=3, sticky=(tk.W))

    def browse(self):
        d = filedialog.askdirectory(initialdir=self.outdir.get())
        if d:
            self.outdir.set(d)

    def parse(self):
        try:
            p = {}
            p['altitude'] = float(self.entries['Altitude (km)'].get())
            p['inclination'] = float(self.entries['Inclination (°)'].get())
            p['eccentricity'] = float(self.entries['Eccentricity'].get())
            p['raan'] = float(self.entries['RAAN (°)'].get())
            p['argp'] = float(self.entries['Arg Perigee (°)'].get())
            p['nu'] = float(self.entries['True Anomaly (°)'].get())
            p['panel_area'] = float(self.entries['Panel Area (m^2)'].get())
            p['panel_eff'] = float(self.entries['Efficiency (0-1)'].get())
            # start time
            st = self.entries['Start UTC (YYYY-MM-DD HH:MM:SS)'].get()
            p['start_time'] = datetime.strptime(st, '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc)
            p['duration'] = float(self.entries['Duration (hours)'].get())
            p['timestep'] = float(self.entries['Timestep (s)'].get())
            p['output_dir'] = self.outdir.get()
            return p
        except Exception as e:
            messagebox.showerror('Input', f'Invalid input: {e}')
            return None

    def create_orbit(self, params):
        # Create a Poliastro Orbit from Keplerian elements
        if Orbit is None:
            return None
        a = (config.EARTH_RADIUS_KM + params['altitude']) * u.km
        return Orbit.from_classical(Earth, a=a,
                                    ecc=params['eccentricity'] * u.one,
                                    inc=params['inclination'] * u.deg,
                                    raan=params['raan'] * u.deg,
                                    argp=params['argp'] * u.deg,
                                    nu=params['nu'] * u.deg)

    def run(self):
        params = self.parse()
        if not params:
            return
        os.makedirs(params['output_dir'], exist_ok=True)
        self.status.config(text='Running...')
        self.root.update()

        # temporarily set config defaults (simulate.run_simulation uses config if orbit None)
        orig = {k: getattr(config, k) for k in ('ORBIT_ALTITUDE_KM','ORBIT_INCLINATION_DEG','ORBIT_ECCENTRICITY','ORBIT_RAAN_DEG','ORBIT_ARG_PERIGEE_DEG','ORBIT_TRUE_ANOMALY_DEG','PANEL_AREA_M2','PANEL_EFFICIENCY')}
        try:
            config.ORBIT_ALTITUDE_KM = params['altitude']
            config.ORBIT_INCLINATION_DEG = params['inclination']
            config.ORBIT_ECCENTRICITY = params['eccentricity']
            config.ORBIT_RAAN_DEG = params['raan']
            config.ORBIT_ARG_PERIGEE_DEG = params['argp']
            config.ORBIT_TRUE_ANOMALY_DEG = params['nu']
            config.PANEL_AREA_M2 = params['panel_area']
            config.PANEL_EFFICIENCY = params['panel_eff']

            orbit = self.create_orbit(params)
            # use run simulation function from simulate.py
            results = simulate.run_simulation(orbit=orbit, start_time=params['start_time'], duration_hours=params['duration'], time_step_seconds=params['timestep'])
            # Save CSV and plots using functions in visualize.py
            csv_path = os.path.join(params['output_dir'], 'simulation_results.csv')            
            visualize.export_to_csv(results, csv_path)
            visualize.export_power_time_to_csv(results, filename=os.path.join(params['output_dir'], 'power_generation_time.csv'))
            visualize.plot_power_vs_time(results, save_path=os.path.join(params['output_dir'], 'power_vs_time.png'))
            visualize.plot_incidence_angle(results, save_path=os.path.join(params['output_dir'], 'incidence_angle.png'))

            self.status.config(text=f"Done — files saved to {params['output_dir']}")
            messagebox.showinfo('Done', f'Outputs saved to:\n{params["output_dir"]}')
        except Exception as e:
            messagebox.showerror('Error', str(e))


def main():
    root = tk.Tk()
    GUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
