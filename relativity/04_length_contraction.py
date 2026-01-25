import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, is_interactive

from matplotlib.patches import Rectangle, FancyBboxPatch
from matplotlib.widgets import Slider

def length_contraction_interactive():
    """
    Visualize length contraction of a moving rod.
    Moving objects contract by factor 1/γ along direction of motion.
    """
    fig = plt.figure(figsize=(16, 12))
    
    # Two main plots: rest frame and moving frame
    ax1 = plt.subplot2grid((4, 2), (0, 0), rowspan=2)
    ax2 = plt.subplot2grid((4, 2), (0, 1), rowspan=2)
    ax3 = plt.subplot2grid((4, 2), (2, 0), colspan=2, rowspan=2)
    
    # Slider
    slider_ax = plt.axes([0.2, 0.08, 0.6, 0.03])
    v_slider = Slider(slider_ax, 'Velocity (v/c)', 0.0, 0.95, valinit=0.6, valstep=0.05)
    
    # Rod properties
    L0 = 4.0  # Proper length (rest length) in meters
    rod_center = 5.0  # Center position
    
    def update(v):
        for ax in [ax1, ax2, ax3]:
            ax.clear()
        
        # Speed of light (c=1 in natural units)
        c = 1.0
        
        # Lorentz factor
        gamma = 1.0 / np.sqrt(1.0 - (v**2 / c**2))
        
        # Contracted length as measured in moving frame
        L_contracted = L0 / gamma
        
        # === PLOT 1: Rod at rest ===
        ax1.set_xlim(0, 10)
        ax1.set_ylim(-1, 2)
        ax1.set_xlabel('x (meters)', fontsize=11)
        ax1.set_title('Rod at Rest (Proper Length)', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.set_aspect('equal')
        
        # Draw rod at rest
        rod_rest = FancyBboxPatch(
            (rod_center - L0/2, 0.3), L0, 0.4,
            boxstyle="round,pad=0.05", 
            edgecolor='blue', facecolor='lightblue', linewidth=3
        )
        ax1.add_patch(rod_rest)
        
        # Mark endpoints
        ax1.plot([rod_center - L0/2, rod_center + L0/2], [0.5, 0.5], 'bo', markersize=10)
        ax1.arrow(rod_center - L0/2 - 0.5, -0.5, 0, 0.6, head_width=0.2, head_length=0.1, fc='blue', ec='blue')
        ax1.arrow(rod_center + L0/2 + 0.5, -0.5, 0, 0.6, head_width=0.2, head_length=0.1, fc='blue', ec='blue')
        ax1.plot([rod_center - L0/2, rod_center + L0/2], [-0.3, -0.3], 'b-', linewidth=2)
        ax1.text(rod_center, -0.5, f'L₀ = {L0:.1f}m', ha='center', fontsize=11, fontweight='bold')
        
        ax1.text(5.0, 1.7, 'Observer at rest with rod', fontsize=9, style='italic', ha='center')
        
        # === PLOT 2: Rod moving ===
        ax2.set_xlim(0, 10)
        ax2.set_ylim(-1, 2)
        ax2.set_xlabel('x (meters)', fontsize=11)
        ax2.set_title(f'Rod Moving at v={v:.2f}c (Contracted)', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.set_aspect('equal')
        
        if v > 0:
            # Draw contracted rod
            rod_moving = FancyBboxPatch(
                (rod_center - L_contracted/2, 0.3), L_contracted, 0.4,
                boxstyle="round,pad=0.05",
                edgecolor='red', facecolor='lightcoral', linewidth=3
            )
            ax2.add_patch(rod_moving)
            
            # Mark endpoints
            ax2.plot([rod_center - L_contracted/2, rod_center + L_contracted/2], [0.5, 0.5], 'ro', markersize=10)
            ax2.arrow(rod_center - L_contracted/2 - 0.5, -0.5, 0, 0.6, head_width=0.2, head_length=0.1, fc='red', ec='red')
            ax2.arrow(rod_center + L_contracted/2 + 0.5, -0.5, 0, 0.6, head_width=0.2, head_length=0.1, fc='red', ec='red')
            ax2.plot([rod_center - L_contracted/2, rod_center + L_contracted/2], [-0.3, -0.3], 'r-', linewidth=2)
            ax2.text(rod_center, -0.5, f"L = L₀/γ = {L_contracted:.2f}m", ha='center', fontsize=11, fontweight='bold')
            
            # Velocity arrow
            ax2.arrow(rod_center, 1.2, 1.5*v, 0, head_width=0.15, head_length=0.2, fc='black', ec='black', linewidth=2)
            ax2.text(rod_center + 0.75*v, 1.5, f'v = {v:.2f}c', ha='center', fontsize=10, fontweight='bold')
        else:
            # At v=0, show same as rest frame
            rod_stationary = FancyBboxPatch(
                (rod_center - L0/2, 0.3), L0, 0.4,
                boxstyle="round,pad=0.05",
                edgecolor='blue', facecolor='lightblue', linewidth=3
            )
            ax2.add_patch(rod_stationary)
            ax2.text(rod_center, -0.5, f'L = L₀ = {L0:.1f}m (no contraction at v=0)', 
                    ha='center', fontsize=11, fontweight='bold')
        
        ax2.text(5.0, 1.7, 'Observer at rest (rod moving)', fontsize=9, style='italic', ha='center')
        
        # === PLOT 3: Spacetime diagram ===
        ax3.set_xlim(0, 12)
        ax3.set_ylim(0, 10)
        ax3.set_xlabel('x (meters)', fontsize=11)
        ax3.set_ylabel('ct (meters)', fontsize=11)
        ax3.set_title('Spacetime Diagram: Length Contraction via Simultaneity', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        ax3.set_aspect('equal')
        
        # Light cone
        t_cone = np.linspace(0, 10, 100)
        ax3.plot(t_cone, t_cone, 'r--', linewidth=1, alpha=0.3)
        ax3.plot(-t_cone + 12, t_cone, 'r--', linewidth=1, alpha=0.3)
        
        # Worldlines of rod endpoints (at rest)
        t_max = 8
        ax3.plot([rod_center - L0/2, rod_center - L0/2], [0, t_max], 'b-', linewidth=3, label='Left end (rest)')
        ax3.plot([rod_center + L0/2, rod_center + L0/2], [0, t_max], 'b-', linewidth=3, label='Right end (rest)')
        
        # Simultaneity line for rest frame (horizontal)
        t_simul_rest = 4.0
        ax3.plot([0, 12], [t_simul_rest, t_simul_rest], 'b--', linewidth=2, alpha=0.5, label='Simultaneity (rest frame)')
        ax3.plot(rod_center - L0/2, t_simul_rest, 'bo', markersize=10)
        ax3.plot(rod_center + L0/2, t_simul_rest, 'bo', markersize=10)
        
        # Add measurement annotation for rest frame
        ax3.annotate('', xy=(rod_center + L0/2, t_simul_rest + 0.3), xytext=(rod_center - L0/2, t_simul_rest + 0.3),
                    arrowprops=dict(arrowstyle='<->', color='blue', lw=2))
        ax3.text(rod_center, t_simul_rest + 0.6, f'L₀ = {L0:.1f}m', ha='center', fontsize=10, color='blue', fontweight='bold')
        
        if v > 0.01:
            # Simultaneity line for moving frame (tilted due to relativity of simultaneity)
            # Slope = v (in natural units where c=1)
            # For moving observer, simultaneous events satisfy: t' = constant
            # This means: t - vx/c² = constant, or t = (v/c²)x + constant
            # In natural units (c=1): t = vx + constant
            
            x_simul = np.linspace(0, 12, 100)
            t_simul_moving = v * (x_simul - rod_center) + t_simul_rest
            
            # Only plot where it intersects our view and rod worldlines
            mask = (t_simul_moving >= 0) & (t_simul_moving <= t_max)
            ax3.plot(x_simul[mask], t_simul_moving[mask], 'r--', linewidth=2, alpha=0.7, 
                    label=f'Simultaneity (moving frame, v={v:.2f}c)')
            
            # Find intersections with rod worldlines
            t_left = v * (rod_center - L0/2 - rod_center) + t_simul_rest
            t_right = v * (rod_center + L0/2 - rod_center) + t_simul_rest
            
            if 0 <= t_left <= t_max:
                ax3.plot(rod_center - L0/2, t_left, 'ro', markersize=10)
            if 0 <= t_right <= t_max:
                ax3.plot(rod_center + L0/2, t_right, 'ro', markersize=10)
            
            # Calculate spatial separation in moving frame
            # The contracted length appears because we're measuring "simultaneously" in moving frame
            # which corresponds to different times in rest frame
            delta_t = t_right - t_left
            # In moving frame, both events happen at same t', but spatial separation is contracted
            
            ax3.text(rod_center + 3, t_simul_rest + 2, 
                    f'Moving observer measures:\nL = L₀/γ = {L_contracted:.2f}m',
                    fontsize=10, color='red', fontweight='bold',
                    bbox=dict(boxstyle='round', facecolor='mistyrose', alpha=0.8))
        
        ax3.legend(loc='upper right', fontsize=8, framealpha=0.95)
        
        # Formula box - more compact
        formula_text = f"""Length Contraction:  γ = {gamma:.4f}  |  L = L₀/γ = {L_contracted:.3f}m  |  Factor: {(L_contracted/L0)*100:.1f}%
Key insight: Rod contracts because moving observer's "simultaneous" events (red line) cut through rod's worldline at an angle!"""
        
        fig.text(0.5, 0.01, formula_text, ha='center', fontsize=9,
                family='monospace', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.95))
        
        fig.canvas.draw_idle()
    
    v_slider.on_changed(update)
    update(0.6)
    
    plt.tight_layout(rect=[0, 0.08, 1, 1])
    
    # Ensure output directory exists
    output_dir = Path('./user-data/outputs')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    plt.savefig(output_dir / 'length_contraction.png', dpi=150, bbox_inches='tight')
    if is_interactive:
        plt.show()
    else:
        print(f"Plot saved to {output_dir / 'length_contraction.png'}")

if __name__ == '__main__':
    length_contraction_interactive()
    print("Length contraction visualization complete!")
    print("Note: Length contracts because 'simultaneous' measurements")
    print("in moving frame cut through spacetime at different angle")