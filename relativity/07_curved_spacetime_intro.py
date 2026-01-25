"""
07_curved_spacetime_intro.py - Introduction to general relativity concepts

This script visualizes the fundamental concepts of general relativity:
- Flat vs curved spaces and their geometric properties
- The "rubber sheet" analogy for spacetime curvature
- Geodesics as "straight lines" in curved space
- Gravitational time dilation
- Light bending near massive objects
- The Schwarzschild metric

Key insight: Gravity is not a force, but the curvature of spacetime caused by mass-energy.
Objects in free fall follow geodesics (straightest possible paths) through curved spacetime.
"""

import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

from mpl_toolkits.mplot3d import Axes3D
from matplotlib import cm


def curved_spacetime_intro():
    """
    Comprehensive visualization introducing general relativity concepts.
    Creates 6 subplots covering flat vs curved space, geodesics, and the Schwarzschild metric.
    """
    fig = plt.figure(figsize=(18, 12))
    
    # Physical constants (SI units for some, natural units for others)
    G = 6.674e-11  # Gravitational constant (m³/kg/s²)
    c = 3e8  # Speed of light (m/s)
    M_sun = 1.989e30  # Solar mass (kg)
    
    # ========== PLOT 1: Flat vs curved 2D surfaces ==========
    ax1 = fig.add_subplot(2, 3, 1, projection='3d')
    ax1.set_title('Flat vs Curved 2D Surfaces', fontsize=12, fontweight='bold')
    
    # Flat plane
    u_flat = np.linspace(-1, 1, 20)
    v_flat = np.linspace(-1, 1, 20)
    U_flat, V_flat = np.meshgrid(u_flat, v_flat)
    Z_flat = np.zeros_like(U_flat) - 1.5  # Offset for visibility
    
    ax1.plot_surface(U_flat - 1.5, V_flat, Z_flat, alpha=0.6, color='lightblue',
                    edgecolor='blue', linewidth=0.3)
    
    # Sphere (curved surface with positive curvature)
    u_sphere = np.linspace(0, np.pi, 30)
    v_sphere = np.linspace(0, 2*np.pi, 30)
    U_sphere, V_sphere = np.meshgrid(u_sphere, v_sphere)
    X_sphere = np.sin(U_sphere) * np.cos(V_sphere) + 1.5
    Y_sphere = np.sin(U_sphere) * np.sin(V_sphere)
    Z_sphere = np.cos(U_sphere)
    
    ax1.plot_surface(X_sphere, Y_sphere, Z_sphere, alpha=0.6, cmap=cm.plasma,
                    edgecolor='purple', linewidth=0.1)
    
    # Draw parallel lines on flat plane
    for y in [-0.5, 0, 0.5]:
        ax1.plot([-2.5, -0.5], [y, y], [-1.5, -1.5], 'b-', linewidth=2)
    
    # Draw great circles on sphere (these are "straight" on sphere)
    theta = np.linspace(0, np.pi, 50)
    # Longitude lines that start parallel at equator but meet at poles
    for phi in [0, np.pi/4, np.pi/2]:
        x_gc = np.sin(theta) * np.cos(phi) + 1.5
        y_gc = np.sin(theta) * np.sin(phi)
        z_gc = np.cos(theta)
        ax1.plot(x_gc, y_gc, z_gc, 'purple', linewidth=2)
    
    ax1.text(-1.5, 0, -2.2, 'Flat: Parallel\nlines stay parallel', fontsize=8, ha='center')
    ax1.text(1.5, 0, -1.5, 'Curved: "Parallel"\nlines converge', fontsize=8, ha='center')
    ax1.set_xlim(-3, 3)
    ax1.set_ylim(-1.5, 1.5)
    ax1.set_zlim(-2, 1.5)
    ax1.set_axis_off()
    
    # ========== PLOT 2: Rubber sheet analogy ==========
    ax2 = fig.add_subplot(2, 3, 2, projection='3d')
    ax2.set_title('Spacetime Curvature by Mass\n(Rubber Sheet Analogy)', fontsize=12, fontweight='bold')
    
    # Create curved surface (Schwarzschild-like depression)
    r = np.linspace(0.5, 4, 50)
    theta = np.linspace(0, 2*np.pi, 50)
    R, Theta = np.meshgrid(r, theta)
    
    X = R * np.cos(Theta)
    Y = R * np.sin(Theta)
    # Depression function (not physical, just visualization)
    Z = -2 / (R + 0.1)  # Deeper near center
    
    ax2.plot_surface(X, Y, Z, cmap=cm.viridis, alpha=0.8, 
                    edgecolor='none', linewidth=0)
    
    # Draw grid lines to show deformation
    for r_val in [1, 2, 3]:
        theta_line = np.linspace(0, 2*np.pi, 50)
        x_line = r_val * np.cos(theta_line)
        y_line = r_val * np.sin(theta_line)
        z_line = -2 / (r_val + 0.1) * np.ones_like(theta_line)
        ax2.plot(x_line, y_line, z_line, 'k-', linewidth=1, alpha=0.5)
    
    for theta_val in np.linspace(0, 2*np.pi, 12):
        r_line = np.linspace(0.5, 4, 30)
        x_line = r_line * np.cos(theta_val)
        y_line = r_line * np.sin(theta_val)
        z_line = -2 / (r_line + 0.1)
        ax2.plot(x_line, y_line, z_line, 'k-', linewidth=1, alpha=0.5)
    
    # Mark the mass at center
    ax2.scatter([0], [0], [-2], s=200, c='red', marker='o', label='Mass M')
    ax2.text(0, 0, -1.5, 'M', fontsize=12, fontweight='bold', color='red', ha='center')
    
    ax2.set_zlim(-2.5, 0.5)
    ax2.set_axis_off()
    ax2.view_init(elev=25, azim=45)
    
    # ========== PLOT 3: Geodesics on curved surface ==========
    ax3 = fig.add_subplot(2, 3, 3, projection='3d')
    ax3.set_title('Geodesics: "Straight Lines"\nin Curved Space', fontsize=12, fontweight='bold')
    
    # Draw sphere
    ax3.plot_surface(X_sphere - 1.5, Y_sphere, Z_sphere, alpha=0.4, color='lightgray',
                    edgecolor='gray', linewidth=0.1)
    
    # Great circle (geodesic) - equator
    phi_gc = np.linspace(0, 2*np.pi, 100)
    x_eq = np.cos(phi_gc) - 1.5
    y_eq = np.sin(phi_gc)
    z_eq = np.zeros_like(phi_gc)
    ax3.plot(x_eq, y_eq, z_eq, 'b-', linewidth=3, label='Great circle (geodesic)')
    
    # Another great circle at different inclination
    theta_gc2 = np.linspace(0, 2*np.pi, 100)
    x_gc2 = np.cos(theta_gc2) * np.cos(np.pi/4) - 1.5
    y_gc2 = np.sin(theta_gc2)
    z_gc2 = np.cos(theta_gc2) * np.sin(np.pi/4)
    ax3.plot(x_gc2, y_gc2, z_gc2, 'r-', linewidth=3, label='Another geodesic')
    
    # Non-geodesic path (small circle)
    z_small = 0.7
    r_small = np.sqrt(1 - z_small**2)
    x_small = r_small * np.cos(phi_gc) - 1.5
    y_small = r_small * np.sin(phi_gc)
    z_small_arr = z_small * np.ones_like(phi_gc)
    ax3.plot(x_small, y_small, z_small_arr, 'g--', linewidth=2, alpha=0.7,
            label='Small circle (not geodesic)')
    
    # Mark points
    ax3.scatter([-1.5, -1.5], [1, -1], [0, 0], s=100, c='blue', marker='o')
    ax3.text(-1.5, 1.2, 0, 'A', fontsize=10, fontweight='bold')
    ax3.text(-1.5, -1.2, 0, 'B', fontsize=10, fontweight='bold')
    
    ax3.text(-1.5, 0, -1.5, 'Geodesics = shortest\npaths in curved space', 
            fontsize=9, ha='center')
    ax3.legend(loc='upper right', fontsize=8)
    ax3.set_axis_off()
    
    # ========== PLOT 4: Gravitational time dilation ==========
    ax4 = fig.add_subplot(2, 3, 4)
    ax4.set_title('Gravitational Time Dilation', fontsize=12, fontweight='bold')
    
    # Height from surface
    r_earth = 6.371e6  # Earth radius in meters
    heights = np.linspace(0, 5e7, 500)  # 0 to 50,000 km
    r = r_earth + heights
    
    # Time dilation factor: sqrt(1 - 2GM/rc²)
    # Relative rate compared to far away
    M_earth = 5.972e24
    r_s_earth = 2 * G * M_earth / c**2  # ~9mm for Earth
    
    time_factor = np.sqrt(1 - r_s_earth / r)
    time_factor_surface = np.sqrt(1 - r_s_earth / r_earth)
    
    # Relative to surface
    relative_rate = time_factor / time_factor_surface
    
    ax4.plot(heights / 1e6, (relative_rate - 1) * 1e9, 'b-', linewidth=2.5)
    ax4.axhline(0, color='gray', linestyle='--', alpha=0.5)
    
    # Mark GPS satellite altitude
    gps_altitude = 20.2e6
    gps_rate = np.sqrt(1 - r_s_earth / (r_earth + gps_altitude)) / time_factor_surface
    ax4.axvline(gps_altitude / 1e6, color='red', linestyle='--', alpha=0.7)
    ax4.plot(gps_altitude / 1e6, (gps_rate - 1) * 1e9, 'ro', markersize=10)
    ax4.annotate(f'GPS satellites\n(20,200 km)\n+{(gps_rate-1)*1e9:.1f} ns/s', 
                xy=(gps_altitude/1e6, (gps_rate-1)*1e9), 
                xytext=(gps_altitude/1e6 + 8, (gps_rate-1)*1e9 - 10),
                fontsize=9, arrowprops=dict(arrowstyle='->', color='red'))
    
    ax4.set_xlabel('Height above surface (1000 km)', fontsize=11)
    ax4.set_ylabel('Clock rate difference (ns per second)', fontsize=11)
    ax4.grid(True, alpha=0.3)
    
    # Formula
    ax4.text(0.05, 0.95, r'$\frac{\Delta t_{high}}{\Delta t_{low}} = \sqrt{\frac{1 - 2GM/r_{high}c^2}{1 - 2GM/r_{low}c^2}}$',
            transform=ax4.transAxes, fontsize=11, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
    
    ax4.text(0.05, 0.75, 'Clocks run faster\nin weaker gravity', 
            transform=ax4.transAxes, fontsize=9)
    
    # ========== PLOT 5: Light bending visualization ==========
    ax5 = fig.add_subplot(2, 3, 5)
    ax5.set_title('Light Bending Near Massive Object', fontsize=12, fontweight='bold')
    ax5.set_xlim(-10, 10)
    ax5.set_ylim(-5, 5)
    ax5.set_aspect('equal')
    
    # Draw massive object (star/black hole)
    circle = plt.Circle((0, 0), 1, color='orange', alpha=0.8)
    ax5.add_patch(circle)
    ax5.text(0, 0, 'M', fontsize=12, fontweight='bold', ha='center', va='center')
    
    # Straight path (flat spacetime - what would happen without mass)
    ax5.plot([-10, 10], [2, 2], 'b--', linewidth=1.5, alpha=0.5, 
            label='Path in flat spacetime')
    
    # Bent path (curved spacetime) - using hyperbolic approximation
    x_bent = np.linspace(-10, 10, 200)
    # Simple bending model: y = y0 - k/|x| where deflection peaks at closest approach
    y0 = 2
    impact_param = 2  # Closest approach
    deflection_strength = 0.5  # Exaggerated for visibility
    y_bent = y0 - deflection_strength * np.exp(-np.abs(x_bent) / 3) * np.sign(x_bent) * 0
    
    # More realistic bending using parametric approach
    # Deflection angle ≈ 4GM/(bc²) where b is impact parameter
    from scipy.interpolate import interp1d
    
    # Create bent path manually
    x_before = np.linspace(-10, -1.5, 50)
    y_before = 2 + 0.3 * (1 - np.exp((x_before + 1.5) / 2))
    
    x_close = np.linspace(-1.5, 1.5, 30)
    y_close = 2 - 0.4 * np.cos(x_close * np.pi / 3)
    
    x_after = np.linspace(1.5, 10, 50)
    y_after = 2 - 0.3 * (1 - np.exp(-(x_after - 1.5) / 2)) - 0.8
    
    ax5.plot(x_before, y_before, 'r-', linewidth=2.5)
    ax5.plot(x_close, y_close, 'r-', linewidth=2.5)
    ax5.plot(x_after, y_after, 'r-', linewidth=2.5, label='Path in curved spacetime')
    
    # Light source and observer
    ax5.scatter([-9], [2.2], s=150, c='yellow', marker='*', edgecolors='black', linewidth=1)
    ax5.text(-9, 2.8, 'Light source', fontsize=9, ha='center')
    ax5.scatter([9], [1.2], s=80, c='green', marker='s')
    ax5.text(9, 0.6, 'Observer', fontsize=9, ha='center')
    
    # Deflection angle annotation
    ax5.annotate('', xy=(6, 1.3), xytext=(6, 2),
                arrowprops=dict(arrowstyle='<->', color='purple', lw=1.5))
    ax5.text(6.5, 1.65, 'Δθ', fontsize=10, color='purple')
    
    ax5.set_xlabel('x (arbitrary units)', fontsize=11)
    ax5.set_ylabel('y (arbitrary units)', fontsize=11)
    ax5.legend(loc='lower right', fontsize=9)
    ax5.grid(True, alpha=0.3)
    
    # Note about exaggeration
    ax5.text(0.02, 0.02, 'Note: Bending exaggerated\nfor clarity. Real deflection\n≈ 1.75" near Sun', 
            transform=ax5.transAxes, fontsize=8, verticalalignment='bottom',
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))
    
    # ========== PLOT 6: Schwarzschild metric panel ==========
    ax6 = fig.add_subplot(2, 3, 6)
    ax6.axis('off')
    ax6.set_xlim(0, 10)
    ax6.set_ylim(0, 10)
    ax6.set_title('Schwarzschild Metric', fontsize=12, fontweight='bold')
    
    # Create a small plot for metric components within ax6
    # Using inset axes
    ax6_inset = ax6.inset_axes([0.1, 0.55, 0.8, 0.4])
    
    r_plot = np.linspace(1.1, 10, 200)  # r in units of r_s
    r_s = 1  # Schwarzschild radius = 1
    
    g_tt = -(1 - r_s / r_plot)  # Time-time component
    g_rr = 1 / (1 - r_s / r_plot)  # Radial component
    
    ax6_inset.plot(r_plot, g_tt, 'b-', linewidth=2, label=r'$g_{tt} = -(1-r_s/r)$')
    ax6_inset.plot(r_plot, g_rr, 'r-', linewidth=2, label=r'$g_{rr} = (1-r_s/r)^{-1}$')
    ax6_inset.axhline(0, color='gray', linestyle='--', alpha=0.5)
    ax6_inset.axhline(-1, color='blue', linestyle=':', alpha=0.3)
    ax6_inset.axhline(1, color='red', linestyle=':', alpha=0.3)
    ax6_inset.axvline(1, color='black', linestyle='--', linewidth=2, alpha=0.7)
    ax6_inset.text(1.1, 8, r'$r_s$ (horizon)', fontsize=9, rotation=90)
    
    ax6_inset.set_xlabel(r'$r/r_s$', fontsize=10)
    ax6_inset.set_ylabel('Metric components', fontsize=10)
    ax6_inset.legend(loc='upper right', fontsize=8)
    ax6_inset.set_xlim(0.5, 10)
    ax6_inset.set_ylim(-5, 10)
    ax6_inset.grid(True, alpha=0.3)
    
    # Formula text below
    formulas = r"""
Schwarzschild Metric (spherically symmetric, non-rotating):

$ds^2 = -\left(1-\frac{2GM}{rc^2}\right)c^2 dt^2 + \left(1-\frac{2GM}{rc^2}\right)^{-1}dr^2 + r^2 d\Omega^2$

where $d\Omega^2 = d\theta^2 + \sin^2\theta \, d\phi^2$ (angular part)

Schwarzschild radius: $r_s = \frac{2GM}{c^2}$

For the Sun: $r_s \approx 3$ km
For Earth: $r_s \approx 9$ mm

At $r = r_s$: Event horizon (light cannot escape)
At $r = 0$: Singularity
"""
    
    ax6.text(0.05, 0.45, formulas, fontsize=10, transform=ax6.transAxes,
            verticalalignment='top', family='serif',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.95))
    
    plt.tight_layout()
    
    # Save the figure
    show_or_save(fig, '07_curved_spacetime_intro.png')


if __name__ == '__main__':
    curved_spacetime_intro()
    print("\n" + "="*60)
    print("Curved Spacetime Introduction Visualization Complete!")
    print("="*60)
    print("\nKey insights:")
    print("• Gravity is not a force, but curvature of spacetime")
    print("• Geodesics (straightest paths) replace 'straight lines' in curved space")
    print("• Clocks run slower in stronger gravitational fields")
    print("• Light bends near massive objects (confirmed in 1919 eclipse)")
    print("• Schwarzschild metric describes spacetime around spherical masses")
    print("• Event horizon at r_s = 2GM/c² is where g_tt → 0 and g_rr → ∞")
