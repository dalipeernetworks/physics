# 00_power_series_foundations.py
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, is_interactive

def factorial(n):
    """Calculate factorial (for clarity in formulas)"""
    if n == 0 or n == 1:
        return 1
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

def taylor_lorentz_factor(v, c=1.0, n_terms=5):
    """
    Taylor series expansion of Lorentz factor γ = 1/√(1 - v²/c²)
    
    Using binomial series: (1-x)^(-1/2) = 1 + (1/2)x + (3/8)x² + (5/16)x³ + ...
    where x = v²/c²
    """
    x = (v / c) ** 2
    gamma = 0
    for n in range(n_terms):
        if n == 0:
            coeff = 1
        elif n == 1:
            coeff = 1/2
        else:
            # General term: (2n-1)!! / (2^n * n!) where !! is double factorial
            # Simplified: product of (2k-1)/(2k) for k=1 to n
            coeff = 1
            for k in range(1, n + 1):
                coeff *= (2*k - 1) / (2*k)
        
        gamma += coeff * (x ** n)
    
    return gamma

def relativistic_kinetic_energy_series(v, m=1.0, c=1.0, n_terms=5):
    """
    Relativistic kinetic energy: KE = (γ - 1)mc²
    Expanded as Taylor series
    """
    x = (v / c) ** 2
    ke = 0
    
    # (γ - 1) = (1/2)(v²/c²) + (3/8)(v⁴/c⁴) + ...
    for n in range(1, n_terms + 1):
        if n == 1:
            coeff = 1/2
        else:
            coeff = 1
            for k in range(1, n + 1):
                coeff *= (2*k - 1) / (2*k)
        
        ke += coeff * (x ** n) * m * c**2
    
    return ke

def euler_formula_visualization():
    """
    Comprehensive visualization of power series foundations:
    1. Relativistic energy → Newtonian limit
    2. Euler's formula from sin, cos, exp series
    3. Complex exponential on unit circle
    """
    fig = plt.figure(figsize=(20, 12))
    gs = GridSpec(3, 3, figure=fig, hspace=0.35, wspace=0.3)
    
    # === PLOT 1: Lorentz Factor Expansion ===
    ax1 = fig.add_subplot(gs[0, :2])
    
    c = 1.0  # Natural units
    v_range = np.linspace(0, 0.95, 200)
    
    # Exact Lorentz factor
    gamma_exact = 1.0 / np.sqrt(1.0 - v_range**2 / c**2)
    
    # Taylor approximations with different number of terms
    gamma_1term = np.array([taylor_lorentz_factor(v, c, 1) for v in v_range])
    gamma_2term = np.array([taylor_lorentz_factor(v, c, 2) for v in v_range])
    gamma_3term = np.array([taylor_lorentz_factor(v, c, 3) for v in v_range])
    gamma_5term = np.array([taylor_lorentz_factor(v, c, 5) for v in v_range])
    
    ax1.plot(v_range, gamma_exact, 'k-', linewidth=3, label='Exact: γ = 1/√(1-v²/c²)')
    ax1.plot(v_range, gamma_1term, 'r--', linewidth=2, label='1 term: 1 + (1/2)(v²/c²)')
    ax1.plot(v_range, gamma_2term, 'g--', linewidth=2, label='2 terms: ... + (3/8)(v⁴/c⁴)')
    ax1.plot(v_range, gamma_3term, 'b--', linewidth=2, label='3 terms: ... + (5/16)(v⁶/c⁶)')
    ax1.plot(v_range, gamma_5term, 'm--', linewidth=2, label='5 terms', alpha=0.7)
    
    ax1.set_xlabel('Velocity (v/c)', fontsize=12)
    ax1.set_ylabel('Lorentz Factor γ', fontsize=12)
    ax1.set_title('Taylor Series Expansion of Lorentz Factor', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc='upper left', fontsize=9, framealpha=0.95)
    ax1.set_ylim(0, 5)
    
    # Mark low velocity region
    ax1.axvspan(0, 0.3, alpha=0.1, color='green', label='Newtonian regime')
    ax1.text(0.15, 3.0, 'Newtonian\nregime\n(v << c)', ha='center', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.9))
    
    # === PLOT 2: Kinetic Energy - Newtonian Limit ===
    ax2 = fig.add_subplot(gs[0, 2])
    
    m = 1.0  # Mass in natural units
    v_low = np.linspace(0, 0.5, 100)
    
    # Relativistic kinetic energy (exact)
    gamma_low = 1.0 / np.sqrt(1.0 - v_low**2 / c**2)
    ke_relativistic = (gamma_low - 1) * m * c**2
    
    # Newtonian kinetic energy
    ke_newtonian = 0.5 * m * v_low**2
    
    # First two terms of series
    ke_series_2term = 0.5 * m * v_low**2 + (3/8) * m * v_low**4
    
    ax2.plot(v_low, ke_relativistic, 'k-', linewidth=3, label='Relativistic (exact)')
    ax2.plot(v_low, ke_newtonian, 'b--', linewidth=2, label='Newtonian: (1/2)mv²')
    ax2.plot(v_low, ke_series_2term, 'r:', linewidth=2, label='+ (3/8)mv⁴ correction')
    
    ax2.set_xlabel('Velocity (v/c)', fontsize=11)
    ax2.set_ylabel('Kinetic Energy (mc²)', fontsize=11)
    ax2.set_title('KE: Newtonian Limit', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend(loc='upper left', fontsize=8, framealpha=0.95)
    
    # === PLOT 3: Power Series for e^x, sin(x), cos(x) ===
    ax3 = fig.add_subplot(gs[1, 0])
    
    x = np.linspace(-2*np.pi, 2*np.pi, 500)
    
    # Exact functions
    exp_exact = np.exp(x)
    
    # Taylor series for e^x = 1 + x + x²/2! + x³/3! + ...
    exp_approx = np.zeros_like(x)
    for n in range(10):
        exp_approx += (x ** n) / factorial(n)
    
    # Only plot where reasonable
    mask = exp_approx < 50
    ax3.plot(x[mask], exp_exact[mask], 'k-', linewidth=3, label='e^x (exact)', alpha=0.7)
    ax3.plot(x[mask], exp_approx[mask], 'r--', linewidth=2, label='Taylor (10 terms)')
    
    ax3.set_xlabel('x', fontsize=11)
    ax3.set_ylabel('e^x', fontsize=11)
    ax3.set_title('Exponential Function', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.legend(loc='upper left', fontsize=8, framealpha=0.95)
    ax3.set_ylim(-5, 50)
    
    # === PLOT 4: sin(x) and cos(x) Taylor Series ===
    ax4 = fig.add_subplot(gs[1, 1])
    
    sin_exact = np.sin(x)
    cos_exact = np.cos(x)
    
    # sin(x) = x - x³/3! + x⁵/5! - x⁷/7! + ...
    sin_approx = np.zeros_like(x)
    for n in range(10):
        sign = (-1) ** n
        sin_approx += sign * (x ** (2*n + 1)) / factorial(2*n + 1)
    
    # cos(x) = 1 - x²/2! + x⁴/4! - x⁶/6! + ...
    cos_approx = np.zeros_like(x)
    for n in range(10):
        sign = (-1) ** n
        cos_approx += sign * (x ** (2*n)) / factorial(2*n)
    
    ax4.plot(x, sin_exact, 'b-', linewidth=3, label='sin(x) exact', alpha=0.7)
    ax4.plot(x, sin_approx, 'b--', linewidth=2, label='sin(x) Taylor')
    ax4.plot(x, cos_exact, 'r-', linewidth=3, label='cos(x) exact', alpha=0.7)
    ax4.plot(x, cos_approx, 'r--', linewidth=2, label='cos(x) Taylor')
    
    ax4.set_xlabel('x (radians)', fontsize=11)
    ax4.set_ylabel('Value', fontsize=11)
    ax4.set_title('Trigonometric Functions', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3)
    ax4.legend(loc='lower left', fontsize=8, framealpha=0.95)
    ax4.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
    
    # === PLOT 5: Euler's Formula Derivation ===
    ax5 = fig.add_subplot(gs[1, 2])
    ax5.axis('off')
    
    euler_text = """Euler's Formula Derivation:

Start with Taylor series:

e^x = 1 + x + x²/2! + x³/3! + x⁴/4! + ...

sin(x) = x - x³/3! + x⁵/5! - x⁷/7! + ...

cos(x) = 1 - x²/2! + x⁴/4! - x⁶/6! + ...

Now substitute x = ix (where i² = -1):

e^(ix) = 1 + ix + (ix)²/2! + (ix)³/3! + (ix)⁴/4! + ...

     = 1 + ix - x²/2! - ix³/3! + x⁴/4! + ix⁵/5! - ...

Group real and imaginary parts:

e^(ix) = (1 - x²/2! + x⁴/4! - ...) 
       + i(x - x³/3! + x⁵/5! - ...)

e^(ix) = cos(x) + i·sin(x)  ✓

Special case (x = π):
e^(iπ) = cos(π) + i·sin(π) = -1 + 0
e^(iπ) + 1 = 0

(connects e, i, π, 1, 0!)"""
    
    ax5.text(0.05, 0.95, euler_text, transform=ax5.transAxes,
            fontsize=10, verticalalignment='top', family='monospace',
            bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.9))
    
    # === PLOT 6: Complex Exponential on Unit Circle ===
    ax6 = fig.add_subplot(gs[2, :], projection='polar')
    
    theta = np.linspace(0, 4*np.pi, 1000)
    r = np.ones_like(theta)
    
    # Plot unit circle
    ax6.plot(theta, r, 'b-', linewidth=2, label='e^(iθ) traces unit circle')
    
    # Mark special points
    special_angles = [0, np.pi/2, np.pi, 3*np.pi/2, 2*np.pi]
    special_labels = ['e^(i·0) = 1', 'e^(i·π/2) = i', 'e^(i·π) = -1', 
                     'e^(i·3π/2) = -i', 'e^(i·2π) = 1']
    
    for angle, label in zip(special_angles, special_labels):
        ax6.plot(angle, 1, 'ro', markersize=12)
        # Position text slightly outside
        if angle == 0 or angle == 2*np.pi:
            ha, va = 'left', 'center'
            r_text = 1.3
        elif angle == np.pi:
            ha, va = 'right', 'center'
            r_text = 1.3
        elif angle == np.pi/2:
            ha, va = 'center', 'bottom'
            r_text = 1.25
        else:
            ha, va = 'center', 'top'
            r_text = 1.25
        
        ax6.text(angle, r_text, label, fontsize=10, ha=ha, va=va,
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))
    
    # Show real and imaginary axes
    ax6.plot([0, np.pi], [0, 0], 'k-', linewidth=1, alpha=0.3)
    ax6.plot([np.pi/2, 3*np.pi/2], [0, 0], 'k-', linewidth=1, alpha=0.3)
    
    ax6.set_ylim(0, 1.6)
    ax6.set_title('Euler\'s Formula: e^(iθ) = cos(θ) + i·sin(θ) on Complex Plane',
                 fontsize=13, fontweight='bold', pad=25)
    ax6.grid(True, alpha=0.3)
    
    # === Main Title and Formula Box ===
    fig.suptitle('Power Series Foundations: From Newtonian Physics to Complex Analysis',
                fontsize=16, fontweight='bold', y=0.99)
    
    formula_box = """Key Insights:

1. Relativistic KE = (γ-1)mc² = (1/2)mv² + (3/8)m(v⁴/c²) + ...
   → First term is Newtonian KE! Relativity reduces to Newton at low velocities.

2. Taylor series connects transcendental functions:
   e^(ix) = cos(x) + i·sin(x)  (Euler's formula)
   
3. Both emerge from the same mathematical framework: power series expansions."""
    
    fig.text(0.5, 0.01, formula_box, ha='center', fontsize=10,
            family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.95))
    
    plt.tight_layout(rect=[0, 0.08, 1, 0.96])
    
    # Save output
    output_dir = Path('./user-data/outputs')
    output_dir.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_dir / 'power_series_foundations.png', dpi=150, bbox_inches='tight')
    
    if is_interactive:
        plt.show()
    else:
        print(f"Plot saved to {output_dir / 'power_series_foundations.png'}")

if __name__ == '__main__':
    euler_formula_visualization()
    print("\nPower series foundations visualization complete!")
    print("\nKey connections:")
    print("1. Taylor series reveals Newtonian physics as low-velocity limit of relativity")
    print("2. Same mathematical tool (power series) derives Euler's formula")
    print("3. e^(ix) = cos(x) + i·sin(x) connects exponentials to circular motion")
    print("4. Both relativity and complex analysis built on series expansions!")
