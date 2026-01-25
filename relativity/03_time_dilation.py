import numpy as np

from matplotlib.widgets import Slider

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

def time_dilation_interactive():
    """
    Interactive twin paradox visualization showing time dilation.
    Moving clocks run slower by factor γ.
    """
    fig = plt.figure(figsize=(16, 10))
    
    # Main plot
    ax_main = plt.subplot2grid((3, 2), (0, 0), rowspan=2, colspan=2)
    ax_main.set_xlim(-2, 12)
    ax_main.set_ylim(0, 12)
    ax_main.set_xlabel('x (meters)', fontsize=12)
    ax_main.set_ylabel('ct (meters)', fontsize=12)
    ax_main.set_title('Twin Paradox: Time Dilation Visualization', fontsize=14, fontweight='bold')
    ax_main.grid(True, alpha=0.3)
    ax_main.set_aspect('equal')
    
    # Slider axis
    ax_slider = plt.subplot2grid((3, 2), (2, 0), colspan=2)
    ax_slider.axis('off')
    
    # Initial velocity
    v_init = 0.6
    
    # Create slider
    slider_ax = plt.axes([0.2, 0.15, 0.6, 0.03])
    v_slider = Slider(slider_ax, 'Velocity (v/c)', 0.1, 0.95, valinit=v_init, valstep=0.05)
    
    def update(v):
        ax_main.clear()
        ax_main.set_xlim(-2, 12)
        ax_main.set_ylim(0, 12)
        ax_main.set_xlabel('x (meters)', fontsize=12)
        ax_main.set_ylabel('ct (meters)', fontsize=12)
        ax_main.set_title('Twin Paradox: Time Dilation Visualization', fontsize=14, fontweight='bold')
        ax_main.grid(True, alpha=0.3)
        ax_main.set_aspect('equal')
        
        # Speed of light (we use c=1 in natural units)
        c = 1.0
        
        # Calculate Lorentz factor
        gamma = 1.0 / np.sqrt(1.0 - (v**2 / c**2))
        
        # Light cone
        t_cone = np.linspace(0, 12, 100)
        ax_main.plot(t_cone, t_cone, 'r--', linewidth=2, alpha=0.5, label='Light cone (c)')
        ax_main.plot(-t_cone, t_cone, 'r--', linewidth=2, alpha=0.5)
        
        # Twin A: Stays on Earth (stationary)
        t_earth = np.linspace(0, 10, 100)
        x_earth = np.zeros_like(t_earth)
        ax_main.plot(x_earth, t_earth, 'b-', linewidth=3, 
                    label=f'Twin A (Earth): τ_A = t')
        
        # Twin B: Travels out and back
        # Outbound journey: 0 to t_turn
        t_turn = 5.0  # Turn around time in Earth frame
        t_outbound = np.linspace(0, t_turn, 50)
        x_outbound = v * t_outbound
        
        # Return journey: t_turn to 2*t_turn
        t_return = np.linspace(t_turn, 2*t_turn, 50)
        x_return = v * (2*t_turn - t_return)
        
        ax_main.plot(x_outbound, t_outbound, 'g-', linewidth=3)
        ax_main.plot(x_return, t_return, 'g-', linewidth=3)
        ax_main.plot(x_outbound[-1], t_outbound[-1], 'go', markersize=10, 
                    label='Turnaround event')
        
        # Calculate proper time for Twin B
        # Proper time: τ = t / γ for each leg
        proper_time_B = (2 * t_turn) / gamma
        
        # Mark key events
        ax_main.plot(0, 0, 'ko', markersize=12, label='Start: Both twins at t=0')
        ax_main.plot(0, 2*t_turn, 'bs', markersize=12, label=f'Reunion: Twin A aged {2*t_turn:.1f}m')
        
        # Add tick marks on worldlines to show proper time
        n_ticks = 10
        for i in range(1, n_ticks + 1):
            t_tick = i * (2*t_turn) / n_ticks
            # Twin A ticks (every unit of proper time)
            ax_main.plot([-0.2, 0.2], [t_tick, t_tick], 'b-', linewidth=2)
        
        # Twin B ticks (proper time intervals, which are longer in coordinate time)
        for i in range(1, int(proper_time_B) + 1):
            # Coordinate time corresponding to proper time interval
            t_coord = i * gamma
            if t_coord <= t_turn:
                x_pos = v * t_coord
                # Small perpendicular tick
                dx = -0.2 * (1.0 / np.sqrt(1 + v**2))
                dt = 0.2 * (v / np.sqrt(1 + v**2))
                ax_main.plot([x_pos + dx, x_pos - dx], 
                           [t_coord + dt, t_coord - dt], 'g-', linewidth=2)
            elif t_coord <= 2*t_turn:
                x_pos = v * (2*t_turn - t_coord)
                dx = 0.2 * (1.0 / np.sqrt(1 + v**2))
                dt = 0.2 * (v / np.sqrt(1 + v**2))
                ax_main.plot([x_pos + dx, x_pos - dx], 
                           [t_coord + dt, t_coord - dt], 'g-', linewidth=2)
        
        # Add detailed label for Twin B
        twin_b_label = (f'Twin B (Rocket): τ_B = t/γ = {proper_time_B:.2f}m\n'
                       f'  (v = {v:.2f}c, γ = {gamma:.3f})')
        ax_main.plot([], [], 'g-', linewidth=3, label=twin_b_label)
        
        ax_main.legend(loc='upper left', fontsize=9, framealpha=0.95)
        
        # Add formula box - positioned to avoid overlap with plot elements
        formula_text = f"""Time Dilation: γ = 1/√(1 - v²/c²) = {gamma:.4f}
Proper time: τ = t/γ = Δt × √(1 - v²/c²)
Age diff: Δτ = {2*t_turn:.2f} - {proper_time_B:.2f} = {2*t_turn - proper_time_B:.2f}m
Twin B ages {(1 - proper_time_B/(2*t_turn))*100:.1f}% less!"""
        
        ax_main.text(0.98, 0.35, formula_text, transform=ax_main.transAxes,
                    fontsize=9, verticalalignment='bottom', horizontalalignment='right',
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.95),
                    family='monospace')
        
        fig.canvas.draw_idle()
    
    v_slider.on_changed(update)
    update(v_init)
    
    plt.tight_layout(rect=[0, 0.12, 1, 1])
    
    show_or_save(fig, 'time_dilation.png')

if __name__ == '__main__':
    time_dilation_interactive()
    print("Time dilation visualization complete!")
    print("Note: Tick marks on worldlines show proper time intervals")
    print("Twin B's ticks are spaced further apart in coordinate time (time dilation)")