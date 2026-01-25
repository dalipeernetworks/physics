import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, is_interactive

from matplotlib.patches import Circle, Wedge
import matplotlib.patches as mpatches

def lorentz_transform(x, t, v, c=1.0):
    """Lorentz transformation from rest frame to moving frame"""
    gamma = 1.0 / np.sqrt(1.0 - (v**2 / c**2))
    x_prime = gamma * (x - v * t)
    t_prime = gamma * (t - v * x / c**2)
    return x_prime, t_prime

def invariant_interval_visualization():
    """
    Visualize the invariant interval s² = c²t² - x²
    This quantity is the same in all reference frames (spacetime "distance")
    """
    fig = plt.figure(figsize=(18, 10))
    
    # Three plots: rest frame, moving frame, and interval analysis
    ax1 = plt.subplot(1, 3, 1)
    ax2 = plt.subplot(1, 3, 2)
    ax3 = plt.subplot(1, 3, 3)
    
    # Speed of light (natural units)
    c = 1.0
    v = 0.7  # Velocity of moving frame
    gamma = 1.0 / np.sqrt(1.0 - (v**2 / c**2))
    
    # Define several events with different interval types
    events = [
        {'name': 'Origin', 'x': 0, 'y': 0, 'color': 'black', 'marker': 'o'},
        {'name': 'Timelike A', 'x': 2, 'y': 4, 'color': 'blue', 'marker': 's'},
        {'name': 'Timelike B', 'x': -1, 'y': 3, 'color': 'blue', 'marker': 's'},
        {'name': 'Spacelike C', 'x': 4, 'y': 2, 'color': 'red', 'marker': '^'},
        {'name': 'Spacelike D', 'x': -3, 'y': 1.5, 'color': 'red', 'marker': '^'},
        {'name': 'Lightlike E', 'x': 3, 'y': 3, 'color': 'orange', 'marker': 'd'},
        {'name': 'Lightlike F', 'x': -2.5, 'y': 2.5, 'color': 'orange', 'marker': 'd'},
    ]
    
    # === PLOT 1: Rest frame ===
    ax1.set_xlim(-6, 6)
    ax1.set_ylim(0, 10)
    ax1.set_xlabel('x (meters)', fontsize=11)
    ax1.set_ylabel('ct (meters)', fontsize=11)
    ax1.set_title('Rest Frame (S)', fontsize=13, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.set_aspect('equal')
    
    # Draw light cone from origin
    t_cone = np.linspace(0, 10, 100)
    ax1.fill_betweenx(t_cone, -t_cone, t_cone, alpha=0.1, color='yellow', label='Light cone')
    ax1.plot(t_cone, t_cone, 'r--', linewidth=2, label='Future light cone')
    ax1.plot(-t_cone, t_cone, 'r--', linewidth=2)
    
    # Plot events and intervals
    for event in events:
        ax1.plot(event['x'], event['y'], event['marker'], color=event['color'], 
                markersize=12, markeredgecolor='black', markeredgewidth=1.5)
        ax1.text(event['x'] + 0.3, event['y'] + 0.3, event['name'], fontsize=9)
        
        # Draw line from origin to event
        if event['name'] != 'Origin':
            ax1.plot([0, event['x']], [0, event['y']], 'k--', alpha=0.3, linewidth=1)
            
            # Calculate interval
            s_squared = (c * event['y'])**2 - event['x']**2
            
            # Label with interval
            mid_x, mid_y = event['x']/2, event['y']/2
            if s_squared > 0.1:
                interval_type = 'timelike'
            elif s_squared < -0.1:
                interval_type = 'spacelike'
            else:
                interval_type = 'lightlike'
            
            ax1.text(mid_x, mid_y - 0.4, f"s² = {s_squared:.1f}", 
                    fontsize=8, ha='center',
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
    
    # Legend for regions - positioned to avoid overlapping data points
    ax1.text(-4.5, 8, 'Timelike (s² > 0)\nCausally connected', fontsize=8, ha='center',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.9))
    ax1.text(4.5, 8, 'Spacelike (s² < 0)\nNot causally connected', fontsize=8, ha='center',
            bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.9))
    
    ax1.legend(loc='lower right', fontsize=8, framealpha=0.95)
    
    # === PLOT 2: Moving frame ===
    ax2.set_xlim(-6, 6)
    ax2.set_ylim(0, 10)
    ax2.set_xlabel("x' (meters)", fontsize=11)
    ax2.set_ylabel("ct' (meters)", fontsize=11)
    ax2.set_title(f"Moving Frame (S') at v={v:.2f}c", fontsize=13, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.set_aspect('equal')
    
    # Light cone (invariant - same shape!)
    ax2.fill_betweenx(t_cone, -t_cone, t_cone, alpha=0.1, color='yellow')
    ax2.plot(t_cone, t_cone, 'r--', linewidth=2, label='Future light cone (same!)')
    ax2.plot(-t_cone, t_cone, 'r--', linewidth=2)
    
    # Transform and plot events
    for event in events:
        if event['name'] == 'Origin':
            x_prime, t_prime = 0, 0
        else:
            x_prime, t_prime = lorentz_transform(event['x'], event['y'], v, c)
        
        ax2.plot(x_prime, t_prime, event['marker'], color=event['color'],
                markersize=12, markeredgecolor='black', markeredgewidth=1.5)
        ax2.text(x_prime + 0.3, t_prime + 0.3, event['name'], fontsize=9)
        
        if event['name'] != 'Origin':
            ax2.plot([0, x_prime], [0, t_prime], 'k--', alpha=0.3, linewidth=1)
            
            # Calculate interval in primed frame (should be same!)
            s_squared_prime = (c * t_prime)**2 - x_prime**2
            
            mid_x_prime, mid_y_prime = x_prime/2, t_prime/2
            ax2.text(mid_x_prime, mid_y_prime - 0.4, f"s² = {s_squared_prime:.1f}",
                    fontsize=8, ha='center',
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
    
    ax2.text(-4.5, 8, 'Timelike (s² > 0)\nStill causal!', fontsize=8, ha='center',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.9))
    ax2.text(4.5, 8, 'Spacelike (s² < 0)\nStill not causal!', fontsize=8, ha='center',
            bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.9))
    
    ax2.legend(loc='lower right', fontsize=8, framealpha=0.95)
    
    # === PLOT 3: Interval analysis table ===
    ax3.axis('off')
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 10)
    ax3.set_title('Invariant Interval Analysis', fontsize=13, fontweight='bold')
    
    # Create comparison table
    table_data = []
    headers = ['Event', 'x (S)', 'ct (S)', 's²(S)', "x' (S')", "ct' (S')", "s²(S')", 'Type']
    
    for event in events:
        if event['name'] == 'Origin':
            continue
        
        x, ct = event['x'], event['y']
        s_squared = (c * ct)**2 - x**2
        
        x_prime, t_prime = lorentz_transform(x, ct, v, c)
        s_squared_prime = (c * t_prime)**2 - x_prime**2
        
        if s_squared > 0.1:
            event_type = 'Timelike'
        elif s_squared < -0.1:
            event_type = 'Spacelike'
        else:
            event_type = 'Lightlike'
        
        table_data.append([
            event['name'],
            f"{x:.1f}",
            f"{ct:.1f}",
            f"{s_squared:.2f}",
            f"{x_prime:.1f}",
            f"{t_prime:.1f}",
            f"{s_squared_prime:.2f}",
            event_type
        ])
    
    # Draw table
    cell_height = 0.8
    cell_width = [1.5, 0.8, 0.8, 1.0, 0.8, 0.8, 1.0, 1.2]
    start_y = 8.5
    start_x = 0.5
    
    # Headers
    x_pos = start_x
    for i, header in enumerate(headers):
        ax3.text(x_pos + cell_width[i]/2, start_y, header, ha='center', va='center',
                fontweight='bold', fontsize=9,
                bbox=dict(boxstyle='round,pad=0.3', facecolor='lightgray'))
        x_pos += cell_width[i]
    
    # Data rows
    for row_idx, row in enumerate(table_data):
        y_pos = start_y - (row_idx + 1) * cell_height
        x_pos = start_x
        
        for col_idx, cell in enumerate(row):
            # Highlight s² columns
            if col_idx in [3, 6]:
                bgcolor = 'lightyellow'
            else:
                bgcolor = 'white'
            
            ax3.text(x_pos + cell_width[col_idx]/2, y_pos, str(cell), ha='center', va='center',
                    fontsize=8, bbox=dict(boxstyle='round,pad=0.2', facecolor=bgcolor, alpha=0.7))
            x_pos += cell_width[col_idx]
    
    # Key formulas and insights
    formula_y = start_y - len(table_data) * cell_height - 1.5
    
    formulas = f"""Key Formulas:

Invariant Interval: s² = c²t² - x² = c²t'² - x'²

Classification:
- s² > 0: Timelike (can be causally connected, |Δt| > |Δx|/c)
- s² < 0: Spacelike (cannot be causally connected, |Δx| > c|Δt|)
- s² = 0: Lightlike (on light cone, |Δx| = c|Δt|)

Proper Time: For timelike intervals, τ = √(s²)/c = proper time along worldline
Proper Distance: For spacelike intervals, σ = √(-s²) = proper distance

In moving frame: γ = {gamma:.4f}
Lorentz transform: x' = γ(x - vt), t' = γ(t - vx/c²)

Notice: s²(S) = s²(S') for ALL events! This is the geometric heart of relativity.
The interval is like "distance" in spacetime - same for all observers."""
    
    ax3.text(0.5, formula_y, formulas, fontsize=9, family='monospace', va='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
    
    plt.tight_layout()
    
    # Ensure output directory exists
    output_dir = Path('./user-data/outputs')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    plt.savefig(output_dir / 'invariant_interval.png', dpi=150, bbox_inches='tight')
    if is_interactive:
        plt.show()
    else:
        print(f"Plot saved to {output_dir / 'invariant_interval.png'}")

if __name__ == '__main__':
    invariant_interval_visualization()
    print("Invariant interval visualization complete!")
    print("\nKey insight: s² = c²t² - x² is the SAME in all reference frames")
    print("This is the spacetime analog of distance in Euclidean geometry")
    print("It's what makes spacetime geometry 'absolute' despite relative motion")