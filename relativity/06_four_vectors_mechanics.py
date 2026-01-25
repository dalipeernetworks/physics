"""
06_four_vectors_mechanics.py - Visualize four-momentum and energy-momentum relations

This script visualizes the fundamental concepts of relativistic mechanics:
- Four-momentum p^μ = (E/c, p⃗)
- Energy-momentum relation E² = (pc)² + (mc²)²
- Conservation of four-momentum in collisions
- Photon energy-momentum on the lightlike E = pc line

Key insight: In special relativity, energy and momentum form a four-vector
that transforms under Lorentz transformations, with invariant magnitude (mc)².
"""

import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

from matplotlib.patches import FancyArrowPatch
import matplotlib.patches as mpatches


def gamma(v, c=1.0):
    """Calculate Lorentz factor γ = 1/√(1-v²/c²)"""
    return 1.0 / np.sqrt(1.0 - (v**2 / c**2))


def relativistic_momentum(v, m, c=1.0):
    """Calculate relativistic momentum p = γmv"""
    return gamma(v, c) * m * v


def relativistic_energy(v, m, c=1.0):
    """Calculate relativistic energy E = γmc²"""
    return gamma(v, c) * m * c**2


def four_vectors_mechanics():
    """
    Comprehensive visualization of four-momentum and relativistic mechanics.
    Creates 6 subplots covering all major aspects of relativistic mechanics.
    """
    fig = plt.figure(figsize=(18, 12))
    
    # Natural units: c = 1
    c = 1.0
    m = 1.0  # Rest mass (arbitrary units)
    
    # Create 2x3 subplot grid
    ax1 = plt.subplot(2, 3, 1)
    ax2 = plt.subplot(2, 3, 2)
    ax3 = plt.subplot(2, 3, 3)
    ax4 = plt.subplot(2, 3, 4)
    ax5 = plt.subplot(2, 3, 5)
    ax6 = plt.subplot(2, 3, 6)
    
    # ========== PLOT 1: Relativistic momentum vs velocity ==========
    velocities = np.linspace(0, 0.99*c, 500)
    p_relativistic = relativistic_momentum(velocities, m, c)
    p_newtonian = m * velocities  # Classical: p = mv
    
    ax1.plot(velocities/c, p_relativistic, 'b-', linewidth=2.5, label=r'Relativistic: $p = \gamma m v$')
    ax1.plot(velocities/c, p_newtonian, 'r--', linewidth=2, label=r'Newtonian: $p = mv$')
    
    # Highlight Newtonian regime (v < 0.3c)
    ax1.axvspan(0, 0.3, alpha=0.15, color='green', label='Newtonian regime (v < 0.3c)')
    
    # Mark divergence point
    ax1.axhline(y=5*m*c, color='gray', linestyle=':', alpha=0.5)
    ax1.annotate('p → ∞ as v → c', xy=(0.95, 5), xytext=(0.7, 6),
                fontsize=10, arrowprops=dict(arrowstyle='->', color='black'))
    
    ax1.set_xlabel('Velocity (v/c)', fontsize=11)
    ax1.set_ylabel('Momentum (p/mc)', fontsize=11)
    ax1.set_title('Relativistic vs Newtonian Momentum', fontsize=12, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=9)
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 8)
    ax1.grid(True, alpha=0.3)
    
    # ========== PLOT 2: Energy-momentum relation (mass shell) ==========
    # E² = (pc)² + (mc²)² is a hyperbola
    p_range = np.linspace(-3, 3, 500)
    E_massive = np.sqrt((p_range * c)**2 + (m * c**2)**2)
    E_photon = np.abs(p_range) * c  # Photon: E = |p|c (massless)
    
    ax2.plot(p_range, E_massive, 'b-', linewidth=2.5, label=r'Massive: $E^2 = (pc)^2 + (mc^2)^2$')
    ax2.plot(p_range, E_photon, 'orange', linewidth=2, linestyle='--', label=r'Photon: $E = |p|c$ (m=0)')
    
    # Mark rest energy point (p=0, E=mc²)
    ax2.plot(0, m*c**2, 'ro', markersize=12, markeredgecolor='black', markeredgewidth=1.5,
            label=f'Rest energy: E₀ = mc²')
    ax2.annotate(f'E₀ = mc² = {m*c**2}', xy=(0, m*c**2), xytext=(0.5, m*c**2 + 0.3),
                fontsize=10, arrowprops=dict(arrowstyle='->', color='red'))
    
    ax2.set_xlabel('Momentum (p/mc)', fontsize=11)
    ax2.set_ylabel('Energy (E/mc²)', fontsize=11)
    ax2.set_title('Energy-Momentum Relation (Mass Shell)', fontsize=12, fontweight='bold')
    ax2.legend(loc='upper center', fontsize=9)
    ax2.set_xlim(-3, 3)
    ax2.set_ylim(0, 4)
    ax2.grid(True, alpha=0.3)
    ax2.set_aspect('equal')
    
    # ========== PLOT 3: Four-momentum vector diagram ==========
    ax3.set_xlim(-0.5, 4)
    ax3.set_ylim(0, 5)
    ax3.set_xlabel('Momentum p (mc)', fontsize=11)
    ax3.set_ylabel('Energy E/c (mc)', fontsize=11)
    ax3.set_title('Four-Momentum Vectors on Mass Shell', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.set_aspect('equal')
    
    # Draw mass shell hyperbola
    p_shell = np.linspace(0, 3.5, 200)
    E_shell = np.sqrt(p_shell**2 + m**2)
    ax3.plot(p_shell, E_shell, 'k--', linewidth=1.5, alpha=0.5, label='Mass shell')
    
    # Draw four-momentum vectors for different velocities
    v_values = [0, 0.3, 0.5, 0.7, 0.9]
    colors = plt.cm.viridis(np.linspace(0.1, 0.9, len(v_values)))
    
    for i, v in enumerate(v_values):
        g = gamma(v, c)
        p = g * m * v
        E = g * m * c**2
        
        # Draw arrow from origin to (p, E/c)
        ax3.annotate('', xy=(p, E/c), xytext=(0, 0),
                    arrowprops=dict(arrowstyle='->', color=colors[i], lw=2.5))
        ax3.plot(p, E/c, 'o', color=colors[i], markersize=8, markeredgecolor='black')
        
        # Label with velocity
        ax3.text(p + 0.1, E/c + 0.1, f'v={v}c', fontsize=8, color=colors[i])
    
    # Show invariant magnitude
    ax3.text(2.5, 1.5, r'Invariant: $(E/c)^2 - p^2 = (mc)^2$', fontsize=10,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
    
    ax3.legend(loc='upper left', fontsize=9)
    
    # ========== PLOT 4: Particle collision diagram ==========
    ax4.set_xlim(-5, 5)
    ax4.set_ylim(-3, 3)
    ax4.set_xlabel('Momentum p (mc)', fontsize=11)
    ax4.set_ylabel('Energy E/c (mc)', fontsize=11)
    ax4.set_title('Four-Momentum Conservation in Collision', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    ax4.axhline(0, color='black', linewidth=0.5)
    ax4.axvline(0, color='black', linewidth=0.5)
    
    # Before collision: two particles approaching
    # Particle 1: moving right at 0.6c
    v1 = 0.6 * c
    m1 = 1.0
    g1 = gamma(v1, c)
    p1 = g1 * m1 * v1
    E1 = g1 * m1 * c**2
    
    # Particle 2: moving left at 0.4c
    v2 = -0.4 * c
    m2 = 1.5
    g2 = gamma(v2, c)
    p2 = g2 * m2 * v2
    E2 = g2 * m2 * c**2
    
    # Total four-momentum before
    p_total = p1 + p2
    E_total = E1 + E2
    
    # Draw BEFORE vectors (dashed)
    ax4.annotate('', xy=(p1, E1/c), xytext=(0, 0),
                arrowprops=dict(arrowstyle='->', color='blue', lw=2, linestyle='--'))
    ax4.annotate('', xy=(p2, E2/c), xytext=(0, 0),
                arrowprops=dict(arrowstyle='->', color='red', lw=2, linestyle='--'))
    ax4.text(p1 + 0.1, E1/c + 0.1, f'p₁ᵇᵉᶠᵒʳᵉ', fontsize=9, color='blue')
    ax4.text(p2 - 0.5, E2/c + 0.1, f'p₂ᵇᵉᶠᵒʳᵉ', fontsize=9, color='red')
    
    # After collision (perfectly inelastic - particles merge)
    # Invariant mass: s = (E₁+E₂)²/c⁴ - (p₁+p₂)²/c²
    s = (E_total/c**2)**2 - (p_total/c)**2
    M_final = np.sqrt(s) if s > 0 else 0  # Invariant mass of combined system
    
    # Final state (single particle with total momentum)
    ax4.annotate('', xy=(p_total, E_total/c), xytext=(0, 0),
                arrowprops=dict(arrowstyle='->', color='green', lw=3))
    ax4.text(p_total + 0.1, E_total/c + 0.2, f'p_total', fontsize=10, color='green', fontweight='bold')
    
    # Conservation statement
    conservation_text = f"""Conservation:
Σp_before = {p1:.2f} + {p2:.2f} = {p_total:.2f}
ΣE_before = {E1:.2f} + {E2:.2f} = {E_total:.2f}
Σp^μ_before = Σp^μ_after ✓"""
    ax4.text(-4.5, -2.5, conservation_text, fontsize=9, family='monospace',
            bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.9))
    
    # Legend
    ax4.plot([], [], 'b--', linewidth=2, label='Particle 1 (before)')
    ax4.plot([], [], 'r--', linewidth=2, label='Particle 2 (before)')
    ax4.plot([], [], 'g-', linewidth=3, label='Total (conserved)')
    ax4.legend(loc='upper right', fontsize=9)
    
    # ========== PLOT 5: Photon energy-momentum ==========
    ax5.set_xlim(0, 4)
    ax5.set_ylim(0, 4)
    ax5.set_xlabel('Momentum p (arbitrary)', fontsize=11)
    ax5.set_ylabel('Energy E (arbitrary)', fontsize=11)
    ax5.set_title('Photon Energy-Momentum (E = pc = hf)', fontsize=12, fontweight='bold')
    ax5.grid(True, alpha=0.3)
    ax5.set_aspect('equal')
    
    # Light cone: E = pc
    p_photon = np.linspace(0, 4, 100)
    ax5.plot(p_photon, p_photon, 'k-', linewidth=2, label=r'$E = pc$ (massless)')
    
    # Different frequency photons (color-coded by wavelength)
    # Higher frequency = higher energy = more momentum
    photons = [
        {'name': 'Radio', 'E': 0.5, 'color': 'red', 'wavelength': '~m'},
        {'name': 'Infrared', 'E': 1.0, 'color': 'darkred', 'wavelength': '~μm'},
        {'name': 'Visible', 'E': 1.5, 'color': 'green', 'wavelength': '~500nm'},
        {'name': 'UV', 'E': 2.0, 'color': 'purple', 'wavelength': '~100nm'},
        {'name': 'X-ray', 'E': 2.8, 'color': 'blue', 'wavelength': '~nm'},
        {'name': 'Gamma', 'E': 3.5, 'color': 'black', 'wavelength': '~pm'},
    ]
    
    for photon in photons:
        E = photon['E']
        p = E / c  # E = pc for massless particles
        ax5.plot(p, E, 'o', color=photon['color'], markersize=12, markeredgecolor='black')
        ax5.annotate(f"{photon['name']}\n(λ{photon['wavelength']})", xy=(p, E), 
                    xytext=(p + 0.15, E + 0.1), fontsize=8, color=photon['color'])
    
    # Formula box
    ax5.text(0.3, 3.5, r'$E = hf = \frac{hc}{\lambda} = pc$', fontsize=11,
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))
    ax5.text(0.3, 3.0, r'Higher frequency → More energy → More momentum', fontsize=9)
    
    ax5.legend(loc='lower right', fontsize=9)
    
    # ========== PLOT 6: Formula reference panel ==========
    ax6.axis('off')
    ax6.set_xlim(0, 10)
    ax6.set_ylim(0, 10)
    ax6.set_title('Four-Vector Mechanics: Key Formulas', fontsize=12, fontweight='bold')
    
    formulas = r"""
FOUR-MOMENTUM
━━━━━━━━━━━━━
Four-momentum:    p^μ = (E/c, p⃗) = (E/c, pₓ, pᵧ, p_z)

Lorentz factor:   γ = 1/√(1 - v²/c²)

Relativistic momentum:  p = γmv

Relativistic energy:    E = γmc²

Rest energy:            E₀ = mc²


ENERGY-MOMENTUM RELATION
━━━━━━━━━━━━━━━━━━━━━━━━
E² = (pc)² + (mc²)²    (Dispersion relation)

Invariant mass: m² = E²/c⁴ - p²/c²

For photons (m=0): E = pc = hf = hc/λ


FOUR-MOMENTUM CONSERVATION
━━━━━━━━━━━━━━━━━━━━━━━━━━
In any collision: Σp^μ_before = Σp^μ_after

This means BOTH:
  • ΣE_before = ΣE_after   (energy conservation)
  • Σp⃗_before = Σp⃗_after  (momentum conservation)


LORENTZ TRANSFORMATION OF p^μ
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
E' = γ(E - vp)
p' = γ(p - vE/c²)

(Same form as spacetime coordinates!)
"""
    
    ax6.text(0.05, 0.95, formulas, fontsize=10, family='monospace',
            transform=ax6.transAxes, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.95))
    
    plt.tight_layout()
    
    # Save the figure
    show_or_save(fig, '06_four_vectors_mechanics.png')


if __name__ == '__main__':
    four_vectors_mechanics()
    print("\n" + "="*60)
    print("Four-Vectors and Relativistic Mechanics Visualization Complete!")
    print("="*60)
    print("\nKey insights:")
    print("• Relativistic momentum p = γmv diverges as v → c")
    print("• Energy-momentum relation E² = (pc)² + (mc²)² is a hyperbola")
    print("• Four-momentum p^μ = (E/c, p) is a 4-vector that transforms like spacetime")
    print("• The invariant mass m² = E²/c⁴ - p²/c² is the same in all frames")
    print("• Photons have m=0, so E = pc (lie on the light cone)")
    print("• Conservation of four-momentum: both energy AND momentum are conserved")
