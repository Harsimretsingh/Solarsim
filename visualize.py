
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime
import numpy as np


def plot_power_vs_time(results, save_path=None):
    """
    Plot power generation over time.
    
    Args:
        results: List of result dictionaries from simulation
        save_path: Optional path to save plot (if None, displays plot)
    """
    # Extract data
    timestamps = [r['timestamp'] for r in results]
    powers = [r['power_watts'] for r in results]
    in_eclipse = [r['in_eclipse'] for r in results]
    
    # Create figure
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    
    # Plot power
    ax1.plot(timestamps, powers, 'b-', linewidth=1, label='Power Generation')
    ax1.set_ylabel('Power (W)')
    ax1.set_title('Solar Panel Power Generation Over Time')
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    # Highlight eclipse periods
    eclipse_times = [t for t, e in zip(timestamps, in_eclipse) if e]
    eclipse_powers = [p for p, e in zip(powers, in_eclipse) if e]
    if eclipse_times:
        ax1.scatter(eclipse_times, eclipse_powers, c='red', s=10, alpha=0.5, label='Eclipse')
        ax1.legend()
    
    # Plot eclipse status
    ax2.fill_between(timestamps, [1 if e else 0 for e in in_eclipse], 
                     alpha=0.5, color='red', label='Eclipse')
    ax2.set_ylabel('Eclipse Status')
    ax2.set_xlabel('Time')
    ax2.set_ylim(-0.1, 1.1)
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(['Sunlit', 'Eclipse'])
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150)
        print(f"Plot saved to {save_path}")
    else:
        plt.show()

def export_power_time_to_csv(results, filename='power_generation_time.csv'):
    """
    Export power generation vs time  to CSV file.
    
    Args:
        results: List of result dictionaries from simulation
        filename: Output CSV filename
    """
    df_data = []
    for r in results:
        row = {
            'timestamp': r['timestamp'],
            'power_watts': r['power_watts'],
            'in_eclipse': r['in_eclipse'],
        }
        df_data.append(row)
    
    df = pd.DataFrame(df_data)
    df.to_csv(filename, index=False)
    print(f"Results exported to {filename}")

def export_to_csv(results, filename='simulation_results.csv'):
    """
    Export simulation results to CSV file.
    
    Args:
        results: List of result dictionaries from simulation
        filename: Output CSV filename
    """
    
    # Convert to DataFrame
    df_data = []
    for r in results:
        row = {
            'timestamp': r['timestamp'],
            'power_watts': r['power_watts'],
            'in_eclipse': r['in_eclipse'],
            'incidence_angle_deg': r['incidence_angle_deg'],
            'cos_incidence': r['cos_incidence'],
            'altitude_km': r['altitude_km'],
            'position_x_km': r['position_km'][0],
            'position_y_km': r['position_km'][1],
            'position_z_km': r['position_km'][2]
        }
        df_data.append(row)
    
    df = pd.DataFrame(df_data)
    df.to_csv(filename, index=False)
    print(f"Results exported to {filename}")

def plot_incidence_angle(results, save_path=None):
    """
    Plot solar incidence angle over time.
    Args:
        results: List of result dictionaries from simulation
        save_path: Optional path to save plot
    """

    timestamps = [r['timestamp'] for r in results]
    angles = [r['incidence_angle_deg'] for r in results]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(timestamps, angles, 'g-', linewidth=1)
    ax.set_xlabel('Time')
    ax.set_ylabel('Incidence Angle (degrees)')
    ax.set_title('Solar Panel Incidence Angle Over Time')
    ax.grid(True, alpha=0.3)
    ax.axhline(y=90, color='r', linestyle='--', alpha=0.5, label='90° (edge-on)')
    ax.legend()
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=150)
        print(f"Plot saved to {save_path}")
    else:
        plt.show()


if __name__ == "__main__":
    # Quick run to see if it works
    from simulate import run_simulation
    from statistics import generate_report
    print("Running simulation...")
    results = run_simulation(duration_hours=10.0)  # Short test run

    print (type(results))
    print("\nCreating plots...")
    export_power_time_to_csv(results, filename='power_generation_time.csv')
    plot_power_vs_time(results, save_path='power_vs_time.png')
    plot_incidence_angle(results, save_path='incidence_angle.png')
    
    print("\nExporting to CSV...")
    export_to_csv(results, 'simulation_results.csv')

