import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

from matplotlib.patches import Rectangle

def lorentz_transform(x, t, v):
    """Transform coordinates from rest frame to frame moving at velocity v"""
    gamma = 1 / np.sqrt(1 - v**2)
    x_prime = gamma * (x - v * t)
    t_prime = gamma * (t - v * x)
    return x_prime, t_prime

def plot_lorentz_transformation(v=0.6):
    """
    Show how spacetime grid transforms between frames
    v: velocity of moving frame (in units of c)
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    
    # === LEFT: Rest frame (unprimed) ===
    ax1.set_xlim(-5, 5)
    ax1.set_ylim(0, 10)
    ax1.set_xlabel('x (meters)', fontsize=12)
    ax1.set_ylabel('ct (meters)', fontsize=12)
    ax1.set_title('Rest Frame (S)', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.set_aspect('equal')
    
    # Draw grid in rest frame
    for x_grid in range(-4, 5, 1):
        ax1.axvline(x_grid, color='gray', alpha=0.3, linestyle='-')
    for t_grid in range(0, 11, 1):
        ax1.axhline(t_grid, color='gray', alpha=0.3, linestyle='-')
    
    # Light cone
    t_cone = np.linspace(0, 10, 100)
    ax1.plot(t_cone, t_cone, 'r--', linewidth=2, label='Light cone')
    ax1.plot(-t_cone, t_cone, 'r--', linewidth=2)
    
    # Event A at origin
    ax1.plot(0, 0, 'ko', markersize=10, label='Event A (origin)')
    
    # Event B
    event_B_x, event_B_t = 3, 5
    ax1.plot(event_B_x, event_B_t, 'bs', markersize=10, label=f'Event B ({event_B_x}, {event_B_t})')
    
    # Worldline of moving observer
    x_moving = v * t_cone
    ax1.plot(x_moving, t_cone, 'g-', linewidth=2, 
             label=f"Moving observer's worldline (v={v}c)")
    
    ax1.legend(loc='upper left', fontsize=9, framealpha=0.95)
    
    # === RIGHT: Moving frame (primed) ===
    ax2.set_xlim(-5, 5)
    ax2.set_ylim(0, 10)
    ax2.set_xlabel("x' (meters)", fontsize=12)
    ax2.set_ylabel("ct' (meters)", fontsize=12)
    ax2.set_title(f"Moving Frame (S') at v={v}c", fontsize=14, fontweight='bold')
    ax2.set_aspect('equal')
    
    # Transform grid lines from rest frame
    gamma = 1 / np.sqrt(1 - v**2)
    
    # Transform vertical lines (constant x in S frame)
    for x_grid in range(-4, 5, 1):
        t_line = np.linspace(0, 10, 50)
        x_line = np.full_like(t_line, x_grid)
        x_prime, t_prime = lorentz_transform(x_line, t_line, v)
        ax2.plot(x_prime, t_prime, 'gray', alpha=0.5, linestyle='-')
    
    # Transform horizontal lines (constant t in S frame)
    for t_grid in range(0, 11, 1):
        x_line = np.linspace(-5, 5, 50)
        t_line = np.full_like(x_line, t_grid)
        x_prime, t_prime = lorentz_transform(x_line, t_line, v)
        # Only plot if in bounds
        mask = (t_prime >= 0) & (t_prime <= 10) & (x_prime >= -5) & (x_prime <= 5)
        if mask.any():
            ax2.plot(x_prime[mask], t_prime[mask], 'gray', alpha=0.5, linestyle='-')
    
    # Light cone (invariant!)
    ax2.plot(t_cone, t_cone, 'r--', linewidth=2, label='Light cone (same!)')
    ax2.plot(-t_cone, t_cone, 'r--', linewidth=2)
    
    # Transform events
    ax2.plot(0, 0, 'ko', markersize=10, label='Event A (still at origin)')
    
    event_B_x_prime, event_B_t_prime = lorentz_transform(event_B_x, event_B_t, v)
    ax2.plot(event_B_x_prime, event_B_t_prime, 'bs', markersize=10, 
             label=f"Event B ({event_B_x_prime:.2f}, {event_B_t_prime:.2f})")
    
    # Moving observer is now stationary!
    ax2.axvline(0, color='g', linewidth=2, linestyle='-', 
                label="Moving observer (now at rest at x'=0)")
    
    ax2.legend(loc='upper left', fontsize=9, framealpha=0.95)
    ax2.grid(True, alpha=0.3)
    
    # Add formulas
    formula_text = f"""Lorentz Transform (v={v}c):  γ = {gamma:.3f}  |  x' = γ(x - vt)  |  t' = γ(t - vx/c²)"""
    
    fig.text(0.5, 0.02, formula_text, ha='center', fontsize=10, 
             family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.95))
    
    plt.tight_layout(rect=[0, 0.06, 1, 1])
    
    show_or_save(fig, 'lorentz_transform.png')
    
    return gamma

# Run it
gamma = plot_lorentz_transformation(v=0.6)
print(f"\nγ = {gamma:.3f}")
print(f"Time dilation factor: {gamma:.3f}x slower")
print(f"Length contraction: {1/gamma:.3f}x shorter")