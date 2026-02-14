"""
Time-Evolving Double-Slit Interference on Spherical Detector

Visualizes quantum wave propagation through two slits with time evolution.
Uses matplotlib FuncAnimation to show how interference patterns build up
as waves propagate from the slits to a spherical detector screen.

Features:
- 3D spherical surface colored by probability density
- 2D (θ, φ) heatmap projection
- Automatic animation showing time evolution
- Peak coordinate extraction and display
- Dark theme with perceptually uniform colormaps

Usage:
    python time_evolving_double_slit.py              # Non-interactive (saves PNG)
    python time_evolving_double_slit.py --interactive # Interactive mode (browser)
"""

import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

from mpl_toolkits.mplot3d import Axes3D
from matplotlib import cm
from matplotlib.animation import FuncAnimation
from wave_propagator import WavePropagator


def time_evolving_interference():
    """
    Main visualization function with 3-panel animated layout.

    Creates an animation showing:
    - 3D spherical surface with probability density (magma colormap)
    - 2D (θ, φ) heatmap projection (inferno colormap)
    - Table of top 5 peak coordinates (updated each frame)

    Uses FuncAnimation for automatic time evolution playback at 20 fps.
    """

    # ========== PHYSICS PARAMETERS ==========

    # Test case from TASK.md
    slit1_sph = (2.0, np.pi/2, -0.2)  # (r, θ, φ) in meters and radians
    slit2_sph = (2.0, np.pi/2, 0.2)

    # Detector screen radius (outside slit shell)
    r_screen = 4.0  # meters

    # Wave parameters
    wavelength = 0.5  # meters (tuned for ~5-10 visible fringes)
    omega = 2 * np.pi * 1.0  # rad/s (arbitrary for visualization)
    T = 2 * np.pi / omega  # Full period (1.0 second)

    # Animation parameters
    num_frames = 100
    fps = 20
    interval = 1000 / fps  # milliseconds between frames

    # ========== INITIALIZE PROPAGATOR ==========

    propagator = WavePropagator(
        slit1_sph=slit1_sph,
        slit2_sph=slit2_sph,
        wavelength=wavelength,
        r_screen=r_screen,
        omega=omega
    )

    # ========== CREATE DETECTOR GRID ==========

    # High resolution grid (500×500)
    theta = np.linspace(0, np.pi, 500)
    phi = np.linspace(-np.pi, np.pi, 500)
    THETA, PHI = np.meshgrid(theta, phi)

    # Convert grid to Cartesian for 3D surface plotting
    R = r_screen
    X = R * np.sin(THETA) * np.cos(PHI)
    Y = R * np.sin(THETA) * np.sin(PHI)
    Z = R * np.cos(THETA)

    # ========== SETUP FIGURE AND AXES ==========

    fig = plt.figure(figsize=(18, 12))
    fig.patch.set_facecolor('#1a1a1a')  # Dark theme background

    # Multi-panel layout using subplot2grid
    ax_3d = plt.subplot2grid((4, 2), (0, 0), rowspan=3, projection='3d')
    ax_2d = plt.subplot2grid((4, 2), (0, 1), rowspan=3)
    ax_table = plt.subplot2grid((4, 2), (3, 0), colspan=2)

    ax_table.axis('off')

    # Pre-compute time points for animation
    times = np.linspace(0, T, num_frames)

    # ========== ANIMATION UPDATE FUNCTION ==========

    def update_frame(frame_num):
        """
        Update function called for each animation frame.

        Computes wave function at current time, updates 3D surface,
        2D heatmap, and peak coordinates table.

        Parameters
        ----------
        frame_num : int
            Current frame index (0 to num_frames-1)

        Returns
        -------
        list
            Empty list (for blitting compatibility)
        """
        t = times[frame_num]

        # Compute wave function and probability at time t
        psi, probability = propagator.compute_psi_at_time(THETA, PHI, t)

        # ========== UPDATE 3D SURFACE ==========

        ax_3d.clear()
        ax_3d.set_facecolor('#0d0d0d')

        # Normalize probability for colormap (0 to 1)
        prob_min, prob_max = probability.min(), probability.max()
        if prob_max > prob_min:
            norm_prob = (probability - prob_min) / (prob_max - prob_min)
        else:
            norm_prob = np.zeros_like(probability)

        # Apply magma colormap
        colors = cm.magma(norm_prob)

        # Plot 3D surface
        surf = ax_3d.plot_surface(
            X, Y, Z,
            facecolors=colors,
            shade=False,
            antialiased=True,
            rstride=5,
            cstride=5
        )

        # 3D plot styling
        ax_3d.set_title(
            f'3D Probability Density at t={t:.3f}s',
            color='white',
            fontsize=14,
            fontweight='bold',
            pad=20
        )
        ax_3d.set_xlabel('X (m)', color='white', fontsize=11)
        ax_3d.set_ylabel('Y (m)', color='white', fontsize=11)
        ax_3d.set_zlabel('Z (m)', color='white', fontsize=11)
        ax_3d.tick_params(colors='white', labelsize=9)

        # Set viewing angle
        ax_3d.view_init(elev=20, azim=45)

        # Set axis limits for consistency across frames
        lim = r_screen * 1.1
        ax_3d.set_xlim(-lim, lim)
        ax_3d.set_ylim(-lim, lim)
        ax_3d.set_zlim(-lim, lim)

        # Dark background for 3D pane
        ax_3d.xaxis.pane.fill = False
        ax_3d.yaxis.pane.fill = False
        ax_3d.zaxis.pane.fill = False
        ax_3d.xaxis.pane.set_edgecolor('gray')
        ax_3d.yaxis.pane.set_edgecolor('gray')
        ax_3d.zaxis.pane.set_edgecolor('gray')
        ax_3d.grid(color='gray', alpha=0.3)

        # ========== UPDATE 2D HEATMAP ==========

        ax_2d.clear()
        ax_2d.set_facecolor('#0d0d0d')

        # Plot 2D heatmap with inferno colormap
        im = ax_2d.pcolormesh(
            PHI, THETA, probability,
            cmap='inferno',
            shading='auto'
        )

        # 2D plot styling
        ax_2d.set_xlabel('φ (rad)', color='white', fontsize=12)
        ax_2d.set_ylabel('θ (rad)', color='white', fontsize=12)
        ax_2d.set_title(
            f'2D Projection (θ, φ) at t={t:.3f}s',
            color='white',
            fontsize=14,
            fontweight='bold'
        )
        ax_2d.tick_params(colors='white', labelsize=10)

        # Add colorbar (recreated each frame for simplicity)
        cbar = plt.colorbar(im, ax=ax_2d)
        cbar.set_label('Probability Density', color='white', fontsize=11)
        cbar.ax.tick_params(colors='white', labelsize=9)

        # Grid
        ax_2d.grid(True, alpha=0.2, color='white')

        # ========== UPDATE PEAK COORDINATES TABLE ==========

        # Extract top 5 peaks
        peaks = propagator.get_quantum_event_coords(
            probability, THETA, PHI, num_peaks=5
        )

        ax_table.clear()
        ax_table.axis('off')

        # Build table text
        table_text = f"Top 5 Quantum Event Coordinates at t={t:.3f}s:\n\n"

        if len(peaks) > 0:
            for i, (th, ph) in enumerate(peaks, 1):
                # Display in both radians and degrees
                theta_deg = np.degrees(th)
                phi_deg = np.degrees(ph)
                table_text += (
                    f"  Peak {i}: (θ={th:.3f}, φ={ph:+.3f}) = "
                    f"({theta_deg:.1f}°, {phi_deg:+.1f}°)\n"
                )
        else:
            table_text += "  No distinct peaks detected\n"

        # Display table
        ax_table.text(
            0.05, 0.5,
            table_text,
            fontsize=11,
            color='white',
            family='monospace',
            verticalalignment='center',
            transform=ax_table.transAxes
        )

        return []  # Return empty list for blitting compatibility

    # ========== CREATE ANIMATION ==========

    print(f"Creating animation with {num_frames} frames at {fps} fps...")
    print(f"Time interval: t ∈ [0, {T:.3f}] seconds")

    anim = FuncAnimation(
        fig,
        update_frame,
        frames=num_frames,
        interval=interval,
        blit=False,
        repeat=True
    )

    # ========== OPTIONAL: SAVE TO VIDEO ==========

    # Uncomment to export animation to MP4 (requires ffmpeg):
    # print("Saving animation to video...")
    # anim.save(
    #     'user-data/outputs/time_evolving_double_slit.mp4',
    #     writer='ffmpeg',
    #     fps=fps,
    #     dpi=100,
    #     bitrate=2000
    # )
    # print("Video saved!")

    # ========== SAVE STATIC FRAME AND DISPLAY ==========

    print("Rendering initial frame...")
    show_or_save(fig, 'time_evolving_double_slit.png')


if __name__ == '__main__':
    time_evolving_interference()
