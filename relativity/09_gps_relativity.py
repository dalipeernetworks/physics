"""
09_gps_relativity.py - Practical application: GPS time corrections

This script visualizes how GPS satellites require relativistic corrections:
- Special relativistic time dilation (velocity effect: clocks run slow)
- General relativistic time dilation (gravity effect: clocks run fast)
- Combined net effect and accumulated error
- Positioning error if corrections weren't applied
- Real calculations with actual GPS parameters

Key insight: Without relativistic corrections, GPS would accumulate ~10 km/day
of positioning error! Both SR and GR effects must be included.

Real GPS parameters:
- Satellite altitude: 20,200 km
- Orbital velocity: 3,870 m/s
- Orbital period: 11h 58m
"""

import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

from matplotlib.patches import Circle, Wedge, Arc, FancyArrowPatch
import matplotlib.patches as mpatches


def gps_relativity():
    """
    Comprehensive visualization of relativistic effects in GPS.
    Creates 6 subplots showing orbit, SR/GR effects, and error analysis.
    """
    fig = plt.figure(figsize=(18, 12))
    
    # ==========  PHYSICAL CONSTANTS (SI units) ==========
    c = 299792458  # Speed of light (m/s)
    G = 6.674e-11  # Gravitational constant (m³/kg/s²)
    
    # Earth parameters
    M_earth = 5.972e24  # Earth mass (kg)
    R_earth = 6.371e6  # Earth radius (m)
    
    # GPS satellite parameters
    h_gps = 20.2e6  # Orbital altitude (m) = 20,200 km
    r_gps = R_earth + h_gps  # Orbital radius (m)
    v_gps = 3870  # Orbital velocity (m/s)
    T_orbit = 11 * 3600 + 58 * 60  # Orbital period (s) ≈ 11h 58m
    
    # Schwarzschild radius of Earth
    r_s_earth = 2 * G * M_earth / c**2  # ≈ 8.87 mm
    
    # ========== PLOT 1: GPS satellite orbit diagram ==========
    ax1 = fig.add_subplot(2, 3, 1)
    ax1.set_title('GPS Satellite Constellation', fontsize=12, fontweight='bold')
    ax1.set_aspect('equal')
    
    # Draw Earth
    earth = Circle((0, 0), 1, color='royalblue', alpha=0.8, label='Earth')
    ax1.add_patch(earth)
    
    # GPS orbit (scaled: 1 unit = R_earth)
    orbit_radius = r_gps / R_earth  # ≈ 4.17
    orbit = Circle((0, 0), orbit_radius, fill=False, color='gray', 
                  linestyle='--', linewidth=1.5, label=f'GPS orbit (h = 20,200 km)')
    ax1.add_patch(orbit)
    
    # Draw satellites (6 orbital planes, 4 per plane = 24 total, show some)
    n_satellites = 8
    for i in range(n_satellites):
        angle = 2 * np.pi * i / n_satellites
        x_sat = orbit_radius * np.cos(angle)
        y_sat = orbit_radius * np.sin(angle)
        ax1.plot(x_sat, y_sat, 's', color='red', markersize=10, markeredgecolor='black')
    
    # Draw velocity arrow for one satellite
    sat_angle = 0
    x_sat = orbit_radius * np.cos(sat_angle)
    y_sat = orbit_radius * np.sin(sat_angle)
    ax1.annotate('', xy=(x_sat, y_sat + 0.8), xytext=(x_sat, y_sat),
                arrowprops=dict(arrowstyle='->', color='green', lw=2))
    ax1.text(x_sat + 0.3, y_sat + 0.5, f'v = {v_gps} m/s', fontsize=9, color='green')
    
    # Draw ground station
    ax1.plot([0.9], [0.4], '^', color='green', markersize=12, label='Ground station')
    
    # Draw signal path
    ax1.plot([0.9, orbit_radius], [0.4, 0], 'y--', linewidth=1, alpha=0.7)
    ax1.plot([0.9, orbit_radius*np.cos(np.pi/4)], [0.4, orbit_radius*np.sin(np.pi/4)], 
            'y--', linewidth=1, alpha=0.7)
    
    # Annotations
    ax1.annotate('', xy=(0, orbit_radius), xytext=(0, 1),
                arrowprops=dict(arrowstyle='<->', color='purple', lw=1.5))
    ax1.text(0.2, (1 + orbit_radius)/2, f'h = 20,200 km', fontsize=9, color='purple')
    
    ax1.set_xlim(-6, 6)
    ax1.set_ylim(-6, 6)
    ax1.legend(loc='upper right', fontsize=8)
    ax1.set_xlabel('x (Earth radii)', fontsize=10)
    ax1.set_ylabel('y (Earth radii)', fontsize=10)
    ax1.grid(True, alpha=0.3)
    
    # ========== PLOT 2: Special relativistic time dilation ==========
    ax2 = fig.add_subplot(2, 3, 2)
    ax2.set_title('Special Relativistic Time Dilation\n(Velocity Effect)', fontsize=12, fontweight='bold')
    
    # Range of velocities
    v_range = np.linspace(0, 10000, 500)  # m/s
    
    # Time dilation factor: γ = 1/√(1-v²/c²)
    gamma = 1 / np.sqrt(1 - v_range**2 / c**2)
    
    # Fractional clock slowing: (1 - 1/γ) ≈ v²/(2c²) for v << c
    dt_sr = (1 - 1/gamma) * 1e15  # in femtoseconds per second
    dt_sr_approx = (v_range**2 / (2 * c**2)) * 1e15  # Taylor approx
    
    ax2.plot(v_range/1000, dt_sr, 'b-', linewidth=2.5, label=r'Exact: $1 - 1/\gamma$')
    ax2.plot(v_range/1000, dt_sr_approx, 'r--', linewidth=2, label=r'Approx: $v^2/(2c^2)$')
    
    # Mark GPS velocity
    gamma_gps = 1 / np.sqrt(1 - v_gps**2 / c**2)
    dt_sr_gps = (1 - 1/gamma_gps)  # fractional
    dt_sr_gps_per_day = dt_sr_gps * 86400 * 1e6  # microseconds per day
    
    ax2.axvline(v_gps/1000, color='green', linestyle='--', linewidth=1.5)
    ax2.plot(v_gps/1000, dt_sr_gps * 1e15, 'go', markersize=12)
    ax2.annotate(f'GPS: v = {v_gps/1000:.2f} km/s\nΔt = {dt_sr_gps_per_day:.1f} μs/day\n(clock runs SLOW)',
                xy=(v_gps/1000, dt_sr_gps * 1e15), xytext=(v_gps/1000 + 2, dt_sr_gps * 1e15 + 5),
                fontsize=9, arrowprops=dict(arrowstyle='->', color='green'))
    
    ax2.set_xlabel('Velocity (km/s)', fontsize=11)
    ax2.set_ylabel('Clock slowing (fs per second)', fontsize=11)
    ax2.legend(loc='upper left', fontsize=9)
    ax2.grid(True, alpha=0.3)
    
    # Formula
    ax2.text(0.98, 0.02, r'$\Delta t_{SR} = \Delta t_0 \sqrt{1-v^2/c^2}$' + '\n' +
            r'Moving clocks run SLOW',
            transform=ax2.transAxes, fontsize=10, ha='right', va='bottom',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.9))
    
    # ========== PLOT 3: General relativistic time dilation ==========
    ax3 = fig.add_subplot(2, 3, 3)
    ax3.set_title('General Relativistic Time Dilation\n(Gravitational Effect)', fontsize=12, fontweight='bold')
    
    # Range of altitudes (0 to 50,000 km)
    h_range = np.linspace(0, 50e6, 500)
    r_range = R_earth + h_range
    
    # Gravitational time dilation factor: √(1 - 2GM/rc²)
    factor_r = np.sqrt(1 - r_s_earth / r_range)
    factor_surface = np.sqrt(1 - r_s_earth / R_earth)
    
    # Relative to surface: how much faster/slower compared to surface clocks
    relative_rate = factor_r / factor_surface - 1  # fractional difference
    
    ax3.plot(h_range/1e6, relative_rate * 1e12, 'b-', linewidth=2.5)
    
    # Mark GPS altitude
    factor_gps = np.sqrt(1 - r_s_earth / r_gps)
    dt_gr_gps = factor_gps / factor_surface - 1  # fractional rate difference
    dt_gr_gps_per_day = dt_gr_gps * 86400 * 1e6  # microseconds per day
    
    ax3.axvline(h_gps/1e6, color='green', linestyle='--', linewidth=1.5)
    ax3.plot(h_gps/1e6, dt_gr_gps * 1e12, 'go', markersize=12)
    ax3.annotate(f'GPS: h = 20,200 km\nΔt = +{dt_gr_gps_per_day:.1f} μs/day\n(clock runs FAST)',
                xy=(h_gps/1e6, dt_gr_gps * 1e12), xytext=(h_gps/1e6 + 5, dt_gr_gps * 1e12 - 10),
                fontsize=9, arrowprops=dict(arrowstyle='->', color='green'))
    
    ax3.axhline(0, color='gray', linestyle='--', alpha=0.5)
    
    ax3.set_xlabel('Altitude (1000 km)', fontsize=11)
    ax3.set_ylabel('Clock rate difference (ps per second)', fontsize=11)
    ax3.grid(True, alpha=0.3)
    
    # Formula
    ax3.text(0.98, 0.02, r'$\frac{\Delta t_{high}}{\Delta t_{low}} = \sqrt{\frac{1 - 2GM/r_{high}c^2}{1 - 2GM/r_{low}c^2}}$' + '\n' +
            r'Higher = weaker gravity = clock runs FAST',
            transform=ax3.transAxes, fontsize=9, ha='right', va='bottom',
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))
    
    # ========== PLOT 4: Combined effect ==========
    ax4 = fig.add_subplot(2, 3, 4)
    ax4.set_title('Combined Relativistic Effects', fontsize=12, fontweight='bold')
    
    # Time axis (days)
    days = np.linspace(0, 7, 100)
    
    # SR effect: satellite clocks run SLOW by ~7 μs/day
    sr_effect_per_day = -7.2  # μs/day (negative = slower)
    sr_accumulated = sr_effect_per_day * days
    
    # GR effect: satellite clocks run FAST by ~45 μs/day
    gr_effect_per_day = +45.9  # μs/day (positive = faster)
    gr_accumulated = gr_effect_per_day * days
    
    # Net effect
    net_effect_per_day = sr_effect_per_day + gr_effect_per_day  # ≈ +38.7 μs/day
    net_accumulated = net_effect_per_day * days
    
    ax4.plot(days, sr_accumulated, 'b--', linewidth=2, label=f'SR effect: {sr_effect_per_day:.1f} μs/day')
    ax4.plot(days, gr_accumulated, 'r--', linewidth=2, label=f'GR effect: +{gr_effect_per_day:.1f} μs/day')
    ax4.plot(days, net_accumulated, 'g-', linewidth=3, label=f'Net: +{net_effect_per_day:.1f} μs/day')
    
    ax4.axhline(0, color='gray', linestyle='--', alpha=0.5)
    
    ax4.fill_between(days, net_accumulated, 0, where=net_accumulated > 0, 
                    alpha=0.2, color='green', label='Uncorrected error')
    
    ax4.set_xlabel('Time (days)', fontsize=11)
    ax4.set_ylabel('Accumulated clock difference (μs)', fontsize=11)
    ax4.legend(loc='upper left', fontsize=9)
    ax4.grid(True, alpha=0.3)
    
    # Mark one day
    ax4.axvline(1, color='purple', linestyle=':', alpha=0.5)
    ax4.text(1.1, 200, f'After 1 day:\n+{net_effect_per_day:.1f} μs', fontsize=9, color='purple')
    
    # ========== PLOT 5: Positioning error analysis ==========
    ax5 = fig.add_subplot(2, 3, 5)
    ax5.set_title('Positioning Error Without Corrections', fontsize=12, fontweight='bold')
    
    # Time axis (days)
    days = np.linspace(0, 7, 100)
    
    # Distance error = c × time error
    time_error = net_effect_per_day * days * 1e-6  # seconds
    distance_error = c * time_error / 1000  # km
    
    ax5.plot(days, distance_error, 'r-', linewidth=3)
    ax5.fill_between(days, distance_error, 0, alpha=0.3, color='red')
    
    # Mark critical thresholds
    ax5.axhline(10, color='orange', linestyle='--', linewidth=1.5)
    ax5.text(0.1, 11, '10 km (city-level uncertainty)', fontsize=9, color='orange')
    
    ax5.axhline(1, color='green', linestyle='--', linewidth=1.5)
    ax5.text(0.1, 1.5, '1 km (navigation limit)', fontsize=9, color='green')
    
    # Find when error exceeds 10 km
    days_to_10km = 10 / (c * net_effect_per_day * 1e-6 / 1000)
    ax5.axvline(days_to_10km, color='purple', linestyle=':', alpha=0.7)
    
    ax5.set_xlabel('Time (days)', fontsize=11)
    ax5.set_ylabel('Position error (km)', fontsize=11)
    ax5.set_xlim(0, 7)
    ax5.set_ylim(0, 100)
    ax5.grid(True, alpha=0.3)
    
    # Key insight
    ax5.text(0.5, 0.95, f'Error growth: ~{distance_error[14]:.1f} km/day\nGPS would be useless in hours!',
            transform=ax5.transAxes, fontsize=11, fontweight='bold', va='top',
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))
    
    # ========== PLOT 6: Correction summary table ==========
    ax6 = fig.add_subplot(2, 3, 6)
    ax6.axis('off')
    ax6.set_xlim(0, 10)
    ax6.set_ylim(0, 10)
    ax6.set_title('GPS Relativistic Corrections Summary', fontsize=12, fontweight='bold')
    
    summary = f"""
GPS SATELLITE PARAMETERS
━━━━━━━━━━━━━━━━━━━━━━━━
Orbital altitude:     h = 20,200 km
Orbital radius:       r = 26,571 km (4.17 R_Earth)
Orbital velocity:     v = 3,870 m/s (v/c = 1.29 × 10⁻⁵)
Orbital period:       T = 11h 58m

EARTH PARAMETERS
━━━━━━━━━━━━━━━━
Earth mass:           M = 5.97 × 10²⁴ kg
Earth radius:         R = 6,371 km
Schwarzschild radius: r_s = 8.87 mm


RELATIVISTIC EFFECTS
━━━━━━━━━━━━━━━━━━━━

Special Relativity (velocity):
  Δt_SR = t₀(1 - √(1-v²/c²)) ≈ t₀ × v²/(2c²)
  Effect: -7.2 μs/day (clock runs SLOW)

General Relativity (gravity):
  Δt_GR = t₀(√(1-r_s/r_sat) / √(1-r_s/R_earth) - 1)
  Effect: +45.9 μs/day (clock runs FAST)

NET EFFECT: +38.7 μs/day
━━━━━━━━━━━━━━━━━━━━━━━━━

POSITION ERROR IF UNCORRECTED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Δx = c × Δt = 3×10⁸ × 38.7×10⁻⁶ m/day
Δx ≈ 11.6 km/day

GPS would be useless within hours!
Relativity is essential for everyday navigation.
"""
    
    ax6.text(0.05, 0.95, summary, fontsize=9.5, family='monospace',
            transform=ax6.transAxes, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.95))
    
    plt.tight_layout()
    
    # Save the figure
    show_or_save(fig, '09_gps_relativity.png')


if __name__ == '__main__':
    gps_relativity()
    print("\n" + "="*60)
    print("GPS Relativity Visualization Complete!")
    print("="*60)
    print("\nKey insights:")
    print("• GPS satellites orbit at 20,200 km altitude at 3,870 m/s")
    print("• Special Relativity: moving clocks run SLOW by ~7 μs/day")
    print("• General Relativity: clocks in weaker gravity run FAST by ~46 μs/day")
    print("• Net effect: satellite clocks run fast by ~38.7 μs/day")
    print("• Without corrections: ~10 km/day positioning error!")
    print("• GPS is a practical verification of BOTH SR and GR")
    print("• Satellite clocks are pre-adjusted to compensate")
