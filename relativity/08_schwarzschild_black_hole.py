"""
08_schwarzschild_black_hole.py - Visualize Schwarzschild solution and black hole geometry

This script visualizes the detailed structure of Schwarzschild black holes:
- Metric components showing singularities at r=0 and r=r_s
- Effective potential for orbital mechanics
- Embedding diagram (Flamm's paraboloid)
- Photon sphere and light trajectories
- Gravitational redshift factor
- Penrose diagram showing causal structure

Key insight: The Schwarzschild solution describes the spacetime geometry around
any spherically symmetric, non-rotating massive object. Beyond the event horizon
at r_s = 2GM/c², nothing can escape - not even light.
"""

import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

from mpl_toolkits.mplot3d import Axes3D
from matplotlib import cm
from matplotlib.patches import Circle, Wedge, Arc
import matplotlib.patches as mpatches


def schwarzschild_black_hole():
    """
    Comprehensive visualization of Schwarzschild black hole geometry.
    Creates 6 subplots covering metric, orbits, embedding, and causal structure.
    """
    fig = plt.figure(figsize=(18, 12))
    
    # Physical constants
    G = 6.674e-11  # m³/kg/s²
    c = 3e8  # m/s
    M_sun = 1.989e30  # kg
    
    # For a 1 solar mass black hole
    M = M_sun
    r_s = 2 * G * M / c**2  # Schwarzschild radius ≈ 3 km
    
    # Work in units of r_s for most plots
    
    # ========== PLOT 1: Schwarzschild metric components ==========
    ax1 = fig.add_subplot(2, 3, 1)
    ax1.set_title('Schwarzschild Metric Components', fontsize=12, fontweight='bold')
    
    # r in units of r_s (start just outside horizon)
    r = np.linspace(1.01, 8, 500)
    
    # Metric components
    g_tt = -(1 - 1/r)  # Time-time component
    g_rr = 1 / (1 - 1/r)  # Radial component
    
    ax1.plot(r, g_tt, 'b-', linewidth=2.5, label=r'$g_{tt} = -(1-r_s/r)$')
    ax1.plot(r, g_rr, 'r-', linewidth=2.5, label=r'$g_{rr} = (1-r_s/r)^{-1}$')
    
    # Mark horizon
    ax1.axvline(1, color='black', linestyle='--', linewidth=2, label=r'Event horizon ($r=r_s$)')
    
    # Mark asymptotic values
    ax1.axhline(-1, color='blue', linestyle=':', alpha=0.5)
    ax1.axhline(1, color='red', linestyle=':', alpha=0.5)
    ax1.text(7, -0.8, r'$g_{tt} \to -1$ (flat)', fontsize=9, color='blue')
    ax1.text(7, 1.2, r'$g_{rr} \to 1$ (flat)', fontsize=9, color='red')
    
    # Shade inside horizon
    ax1.axvspan(0, 1, alpha=0.2, color='gray', label='Inside horizon')
    
    ax1.set_xlabel(r'Radius ($r/r_s$)', fontsize=11)
    ax1.set_ylabel('Metric component value', fontsize=11)
    ax1.set_xlim(0, 8)
    ax1.set_ylim(-5, 10)
    ax1.legend(loc='upper right', fontsize=9)
    ax1.grid(True, alpha=0.3)
    
    # ========== PLOT 2: Effective potential for orbits ==========
    ax2 = fig.add_subplot(2, 3, 2)
    ax2.set_title('Effective Potential for Orbits', fontsize=12, fontweight='bold')
    
    r_orbit = np.linspace(1.5, 20, 500)  # Start outside photon sphere
    
    # Different angular momenta (in units where GM = c = 1)
    # L_crit corresponds to ISCO at r = 6M (or 3r_s)
    L_values = [3.0, 3.46, 4.0, 4.5, 5.0]  # L in units of M*c
    colors_L = plt.cm.plasma(np.linspace(0.2, 0.8, len(L_values)))
    
    for i, L in enumerate(L_values):
        # V_eff(r) = -M/r + L²/(2r²) - ML²/r³ (geometric units)
        # In terms of r/r_s: V_eff = -1/(2r') + L'²/(2r'²) - L'²/(2r'³)
        # where r' = r/r_s and L' = L/(Mr_s)
        
        # Effective potential (simplified, with c=G=1 and M=1)
        V_eff = -1/r_orbit + L**2/(2*r_orbit**2) - L**2/r_orbit**3
        
        ax2.plot(r_orbit, V_eff, color=colors_L[i], linewidth=2, 
                label=f'L = {L:.2f}M')
    
    # Mark special radii
    ax2.axvline(3, color='orange', linestyle='--', linewidth=1.5, alpha=0.7)
    ax2.text(3.2, 0.08, 'ISCO\n(r = 3r_s)', fontsize=9, color='orange')
    
    ax2.axvline(1.5, color='yellow', linestyle='--', linewidth=1.5, alpha=0.7)
    ax2.text(1.1, 0.05, 'Photon\nsphere\n(r=1.5r_s)', fontsize=8, color='goldenrod')
    
    ax2.axvline(1, color='black', linestyle='--', linewidth=2)
    ax2.text(0.5, 0.08, 'Horizon', fontsize=9, rotation=90)
    
    ax2.set_xlabel(r'Radius ($r/r_s$)', fontsize=11)
    ax2.set_ylabel(r'Effective potential $V_{eff}$', fontsize=11)
    ax2.set_xlim(0, 20)
    ax2.set_ylim(-0.15, 0.15)
    ax2.legend(loc='upper right', fontsize=8)
    ax2.grid(True, alpha=0.3)
    
    # Formula
    ax2.text(0.02, 0.98, r'$V_{eff} = -\frac{M}{r} + \frac{L^2}{2r^2} - \frac{ML^2}{r^3}$',
            transform=ax2.transAxes, fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
    
    # ========== PLOT 3: Embedding diagram (Flamm's paraboloid) ==========
    ax3 = fig.add_subplot(2, 3, 3, projection='3d')
    ax3.set_title("Embedding Diagram\n(Flamm's Paraboloid)", fontsize=12, fontweight='bold')
    
    # Flamm's paraboloid: z² = 8M(r - 2M) for r > 2M
    # In units of r_s: z² = 4r_s(r - r_s)
    r_embed = np.linspace(1.01, 5, 100)  # r/r_s
    theta_embed = np.linspace(0, 2*np.pi, 60)
    R_embed, Theta_embed = np.meshgrid(r_embed, theta_embed)
    
    X_embed = R_embed * np.cos(Theta_embed)
    Y_embed = R_embed * np.sin(Theta_embed)
    # z = sqrt(4 * r_s * (r - r_s)) = sqrt(4(r' - 1)) where r' = r/r_s
    Z_embed = np.sqrt(4 * (R_embed - 1))
    
    # Also show the negative branch
    Z_embed_neg = -Z_embed
    
    ax3.plot_surface(X_embed, Y_embed, Z_embed, cmap=cm.viridis, alpha=0.7,
                    edgecolor='none')
    ax3.plot_surface(X_embed, Y_embed, Z_embed_neg, cmap=cm.viridis, alpha=0.7,
                    edgecolor='none')
    
    # Draw the "throat" at r = r_s
    theta_throat = np.linspace(0, 2*np.pi, 50)
    x_throat = 1 * np.cos(theta_throat)
    y_throat = 1 * np.sin(theta_throat)
    z_throat = np.zeros_like(theta_throat)
    ax3.plot(x_throat, y_throat, z_throat, 'r-', linewidth=3, label='Event horizon')
    
    # Radial lines
    for theta_val in np.linspace(0, 2*np.pi, 8, endpoint=False):
        r_line = np.linspace(1.01, 5, 50)
        x_line = r_line * np.cos(theta_val)
        y_line = r_line * np.sin(theta_val)
        z_line = np.sqrt(4 * (r_line - 1))
        ax3.plot(x_line, y_line, z_line, 'k-', linewidth=0.5, alpha=0.3)
    
    ax3.set_xlabel('x (r_s)')
    ax3.set_ylabel('y (r_s)')
    ax3.set_zlabel('z (embedding)')
    ax3.view_init(elev=20, azim=45)
    
    ax3.text2D(0.05, 0.05, r'$z^2 = 4r_s(r-r_s)$', transform=ax3.transAxes, fontsize=10,
              bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
    
    # ========== PLOT 4: Photon sphere and trajectories ==========
    ax4 = fig.add_subplot(2, 3, 4)
    ax4.set_title('Photon Sphere and Light Trajectories', fontsize=12, fontweight='bold')
    ax4.set_aspect('equal')
    
    # Draw black hole (event horizon)
    horizon = Circle((0, 0), 1, color='black', label='Event horizon (r = r_s)')
    ax4.add_patch(horizon)
    
    # Photon sphere at r = 1.5 r_s
    photon_sphere = Circle((0, 0), 1.5, fill=False, color='orange', 
                           linestyle='--', linewidth=2, label='Photon sphere (r = 1.5r_s)')
    ax4.add_patch(photon_sphere)
    
    # Draw some photon trajectories
    # These are schematic (exact geodesics would require numerical integration)
    
    # 1. Photon that escapes (large impact parameter)
    theta_escape = np.linspace(0.3, 1.5, 100)
    r_escape = 1.8 + 0.5 * theta_escape + 0.3 * theta_escape**2
    x_escape = r_escape * np.cos(theta_escape + np.pi/2)
    y_escape = r_escape * np.sin(theta_escape + np.pi/2)
    ax4.plot(x_escape, y_escape, 'g-', linewidth=2, label='Escaping photon')
    ax4.annotate('', xy=(x_escape[-1], y_escape[-1]), 
                xytext=(x_escape[-5], y_escape[-5]),
                arrowprops=dict(arrowstyle='->', color='green', lw=2))
    
    # 2. Photon that spirals in (small impact parameter)
    theta_spiral = np.linspace(0, 3*np.pi, 300)
    r_spiral = 3.5 * np.exp(-theta_spiral / 4)
    r_spiral = np.maximum(r_spiral, 0.3)  # Stop at singularity
    x_spiral = r_spiral * np.cos(theta_spiral)
    y_spiral = r_spiral * np.sin(theta_spiral)
    ax4.plot(x_spiral, y_spiral, 'r-', linewidth=2, label='Captured photon')
    
    # 3. Photon on critical orbit (at photon sphere)
    theta_orbit = np.linspace(0, 2*np.pi, 100)
    x_orbit = 1.5 * np.cos(theta_orbit)
    y_orbit = 1.5 * np.sin(theta_orbit)
    ax4.plot(x_orbit, y_orbit, 'yellow', linewidth=3, alpha=0.8, label='Unstable circular orbit')
    
    # Impact parameter annotation
    ax4.annotate('', xy=(0, 3.5), xytext=(2, 3.5),
                arrowprops=dict(arrowstyle='<->', color='purple', lw=1.5))
    ax4.text(1, 3.7, 'b = impact parameter', fontsize=9, color='purple', ha='center')
    
    ax4.set_xlim(-5, 5)
    ax4.set_ylim(-5, 5)
    ax4.set_xlabel(r'x ($r_s$)', fontsize=11)
    ax4.set_ylabel(r'y ($r_s$)', fontsize=11)
    ax4.legend(loc='upper right', fontsize=8)
    ax4.grid(True, alpha=0.3)
    
    # ========== PLOT 5: Gravitational redshift factor ==========
    ax5 = fig.add_subplot(2, 3, 5)
    ax5.set_title('Gravitational Redshift Factor', fontsize=12, fontweight='bold')
    
    r_redshift = np.linspace(1.01, 10, 500)
    
    # Redshift factor (relative to infinity)
    z_factor = np.sqrt(1 - 1/r_redshift)  # sqrt(1 - r_s/r)
    
    # Newtonian approximation (weak field)
    z_newton = 1 - 0.5/r_redshift  # 1 - GM/(rc²)
    
    ax5.plot(r_redshift, z_factor, 'b-', linewidth=2.5, 
            label=r'GR: $\sqrt{1-r_s/r}$')
    ax5.plot(r_redshift, z_newton, 'r--', linewidth=2, 
            label=r'Newtonian: $1 - r_s/(2r)$')
    
    # Mark horizon
    ax5.axvline(1, color='black', linestyle='--', linewidth=2)
    ax5.text(1.1, 0.8, 'Horizon\n(infinite\nredshift)', fontsize=9)
    
    # Photon sphere
    ax5.axvline(1.5, color='orange', linestyle='--', linewidth=1.5, alpha=0.7)
    ax5.plot(1.5, np.sqrt(1 - 1/1.5), 'o', color='orange', markersize=8)
    
    ax5.set_xlabel(r'Radius ($r/r_s$)', fontsize=11)
    ax5.set_ylabel(r'Redshift factor $\sqrt{1-r_s/r}$', fontsize=11)
    ax5.set_xlim(0, 10)
    ax5.set_ylim(0, 1.1)
    ax5.legend(loc='lower right', fontsize=9)
    ax5.grid(True, alpha=0.3)
    
    # Formula
    ax5.text(0.02, 0.98, r'$\frac{\lambda_{observed}}{\lambda_{emitted}} = \frac{1}{\sqrt{1-r_s/r}}$',
            transform=ax5.transAxes, fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
    
    ax5.text(0.02, 0.82, 'Light emitted near\nhorizon is infinitely\nredshifted at ∞',
            transform=ax5.transAxes, fontsize=9)
    
    # ========== PLOT 6: Penrose diagram (simplified) ==========
    ax6 = fig.add_subplot(2, 3, 6)
    ax6.set_title('Penrose Diagram (Conformal)', fontsize=12, fontweight='bold')
    ax6.set_aspect('equal')
    
    # Penrose diagram for Schwarzschild spacetime
    # Simplified version showing key features
    
    # The diagram is a square with corners at i+, i-, i0, i0
    # We'll draw the key regions
    
    # Boundary of diagram
    size = 4
    
    # Future infinity (i+) at top
    ax6.plot([0], [size], 'k^', markersize=15)
    ax6.text(0, size + 0.3, r'$i^+$', fontsize=12, ha='center')
    
    # Past infinity (i-) at bottom
    ax6.plot([0], [-size], 'kv', markersize=15)
    ax6.text(0, -size - 0.4, r'$i^-$', fontsize=12, ha='center')
    
    # Spatial infinity (i0) at sides
    ax6.plot([size], [0], 'ko', markersize=12)
    ax6.plot([-size], [0], 'ko', markersize=12)
    ax6.text(size + 0.3, 0, r'$i^0$', fontsize=12, va='center')
    ax6.text(-size - 0.5, 0, r"$i^{0'}$", fontsize=12, va='center')
    
    # Null infinity (scri+ and scri-)
    ax6.plot([0, size], [size, 0], 'k-', linewidth=2)  # Future null infinity (right)
    ax6.plot([0, -size], [size, 0], 'k-', linewidth=2)  # Future null infinity (left)
    ax6.plot([0, size], [-size, 0], 'k-', linewidth=2)  # Past null infinity (right)
    ax6.plot([0, -size], [-size, 0], 'k-', linewidth=2)  # Past null infinity (left)
    
    # Event horizon (diagonal lines)
    ax6.plot([0, -size/2], [0, size/2], 'r-', linewidth=3, label='Event horizon')
    ax6.plot([0, size/2], [0, size/2], 'r-', linewidth=3)
    ax6.plot([0, -size/2], [0, -size/2], 'r--', linewidth=3)
    ax6.plot([0, size/2], [0, -size/2], 'r--', linewidth=3)
    
    # Singularity (zigzag line at top center)
    x_sing = np.linspace(-size/2, size/2, 20)
    y_sing = size/2 + 0.2 * np.sin(x_sing * 10)
    ax6.plot(x_sing, y_sing, 'purple', linewidth=3, label='Singularity (r=0)')
    
    # Future singularity
    ax6.fill_between(x_sing, y_sing, size/2 * np.ones_like(x_sing), color='purple', alpha=0.3)
    
    # Past singularity (white hole)
    y_sing_past = -size/2 - 0.2 * np.sin(x_sing * 10)
    ax6.plot(x_sing, y_sing_past, 'purple', linewidth=3, linestyle='--')
    
    # Draw some light cones
    def draw_lightcone(ax, x0, y0, size=0.5, color='green', alpha=0.3):
        # Light cones are 45° in Penrose diagram
        ax.fill([x0, x0+size, x0, x0-size, x0], 
                [y0, y0+size, y0+2*size, y0+size, y0], 
                color=color, alpha=alpha)
    
    # Light cones at various points
    draw_lightcone(ax6, 2, -1, 0.4, 'green')
    draw_lightcone(ax6, 1, 0.5, 0.4, 'green')
    draw_lightcone(ax6, -0.5, 1.5, 0.4, 'blue')  # Inside horizon - tilted toward singularity
    
    # Labels
    ax6.text(2.5, 2.5, 'I: Exterior\nRegion', fontsize=9, ha='center',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
    ax6.text(0, 1.5, 'II: Black\nHole', fontsize=9, ha='center',
            bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.7))
    ax6.text(-2.5, 2.5, "I': Exterior\n(mirror)", fontsize=9, ha='center',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
    
    ax6.set_xlim(-5, 5)
    ax6.set_ylim(-5, 5)
    ax6.legend(loc='lower right', fontsize=8)
    ax6.set_xlabel('Conformal coordinate', fontsize=10)
    ax6.set_ylabel('Conformal time', fontsize=10)
    
    # Note
    ax6.text(0.02, 0.02, 'Light travels at 45°\nEverything inside horizon\nmoves toward singularity',
            transform=ax6.transAxes, fontsize=8,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
    
    plt.tight_layout()
    
    # Save the figure
    show_or_save(fig, '08_schwarzschild_black_hole.png')


if __name__ == '__main__':
    schwarzschild_black_hole()
    print("\n" + "="*60)
    print("Schwarzschild Black Hole Visualization Complete!")
    print("="*60)
    print("\nKey insights:")
    print("• Schwarzschild radius r_s = 2GM/c² ≈ 3km for solar mass")
    print("• Event horizon at r = r_s: point of no return")
    print("• Photon sphere at r = 1.5 r_s: unstable circular light orbits")
    print("• ISCO (innermost stable circular orbit) at r = 3 r_s")
    print("• Gravitational redshift → ∞ at horizon")
    print("• Embedding diagram shows the 'throat' geometry")
    print("• Penrose diagram reveals causal structure: nothing escapes!")
