import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

def spacetime_diagram():
    fig, ax = plt.subplots(figsize=(10, 10))
    
    # Axes: x (space) and ct (time in light-units)
    ax.set_xlim(-5, 5)
    ax.set_ylim(0, 10)
    ax.set_xlabel('x (meters)', fontsize=12)
    ax.set_ylabel('ct (meters)', fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal')
    
    # Light cone (45° lines - the "speed limit")
    t = np.linspace(0, 10, 100)
    ax.plot(t, t, 'r--', label='Light ray (right)', linewidth=2)
    ax.plot(-t, t, 'r--', label='Light ray (left)', linewidth=2)
    
    # Stationary object (vertical worldline)
    ax.plot([0, 0], [0, 10], 'b-', label='Stationary object', linewidth=2)
    
    # Moving object at v = 0.5c
    v = 0.5  # in units of c
    ax.plot([v*t_val for t_val in t], t, 'g-', 
            label=f'Object at v={v}c', linewidth=2)
    
    ax.legend(loc='upper right', fontsize=9, framealpha=0.95)
    ax.set_title('Basic Spacetime Diagram')

    show_or_save(fig, 'spacetime_diagram.png')

spacetime_diagram()