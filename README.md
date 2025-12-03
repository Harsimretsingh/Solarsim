# Solarsim — Satellite Solar Panel Power Simulator

 Solarsim is a small toolkit for estimating solar-panel power generation from Earth orbits. It includes a GUI and a simple scriptable pipeline that propagates an orbit, computes Sun/spacecraft geometry, detects eclipses, and estimates instantaneous power for a fixed (anti-nadir) panel.

## Prerequisites

- Python 3.10 or later
- A terminal with pip and venv

Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate    # on Linux
pip install --upgrade pip
pip install -r requirements.txt
```

Required libraries (see `requirements.txt`): numpy, matplotlib, pandas, poliastro/astropy, skyfield. `tkinter` is required for the GUI.

## Quick start

Run the GUI :

```bash
python visualize_gui.py
```

Or run a quick scripted run without the GUI. Edit `run.py`  and change the parameters like orbit and simulation time  then:

```bash
python run.py
```

You can also run `simulate.py` directly (it uses values from `config.py` by default):

```bash
python simulate.py
```

## Files 

- `config.py` — default parameters: orbit, panel, and simulation settings.
- `visualize_gui.py` — compact GUI for quick runs and output saving.
- `gui.py` — original GUI implementation.
- `run_no_gui.py` — tiny script where you edit a few parameters and run without a GUI.
- `simulate.py` — main simulation loop: propagate orbit, compute eclipse/angle/power, collect results.
- `orbit_propagator.py` — wraps poliastro to build/propagate orbits and return positions/periods.
- `sun_position.py` — compute Sun position/direction using ephemerides .
- `eclipse_detector.py` — geometric check for Earth shadow (umbra) on the satellite.
- `solar_panel_orientation.py` — panel normal, incidence angle and sun-facing checks.
- `power_calculator.py` — converts incidence angle, area and efficiency into instantaneous power.
- `visualize.py` — plotting and CSV export helpers.
- `statistics.py` — generate a human-readable summary (text report) with totals and eclipse stats.
- `saved_results/` — default output folder for CSVs, PNGs and reports.

## Outputs

- `simulation_results.csv` — detailed time-series of each timestep (timestamp, power_watts, incidence_angle_deg, in_eclipse, position, etc.)
- `power_generation_time.csv` — compact power vs time series
- `power_vs_time.png`, `incidence_angle.png` — plots for quick inspection
- `simulation_statistics.txt` — short human-readable summary with totals, averages and eclipse percentage

All GUI outputs go to `saved_results/` by default; script runners can be pointed elsewhere.

## Troubleshooting

- If simulations crash on start, ensure `poliastro`, `astropy` and `skyfield` are installed.
- Timestamps are UTC. Use UTC in GUI or adjust `SIM_START_TIME` in `config.py`.
