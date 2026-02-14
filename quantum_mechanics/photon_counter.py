"""
Photon Counter Simulation for Quantum Double-Slit

Simulates the quantum measurement process where individual photons are detected
at discrete (θ, φ) coordinates, building up the interference pattern over time.

This demonstrates how quantum events emerge: instead of a continuous probability
density, the pattern appears as a collection of discrete detection events that
accumulate to reveal the underlying wave function.

Features:
- Stochastic photon emission based on probability density
- Accumulation of detection events over time
- Side-by-side comparison: discrete detections vs continuous probability
- Dark theme visualization

Usage:
    python photon_counter.py              # Non-interactive (saves PNG)
    python photon_counter.py --interactive # Interactive mode (browser)
"""

import numpy as np
import sys
from pathlib import Path

# Add parent directory to path for plot_config import
sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

from matplotlib import cm
from matplotlib.animation import FuncAnimation
from wave_propagator import WavePropagator


def photon_counter_simulation():
    """
    Simulate photon detection events building up the interference pattern.

    Shows two panels:
    - Left: Accumulated photon detection events (discrete points)
    - Right: Underlying probability density (continuous wave function)

    As time progresses, more photons are detected and the discrete pattern
    gradually matches the continuous probability distribution.
    """

    # ========== PHYSICS PARAMETERS ==========

    # Test case from TASK.md
    slit1_sph = (2.0, np.pi/2, -0.2)
    slit2_sph = (2.0, np.pi/2, 0.2)

    # Detector screen
    r_screen = 4.0  # meters

    # Wave parameters
    wavelength = 0.5  # meters
    omega = 2 * np.pi * 1.0  # rad/s
    T = 2 * np.pi / omega  # Period

    # Simulation parameters
    num_frames = 100
    photons_per_frame = 50  # Number of photons detected each frame
    fps = 20
    interval = 1000 / fps

    # ========== INITIALIZE PROPAGATOR ==========

    propagator = WavePropagator(
        slit1_sph=slit1_sph,
        slit2_sph=slit2_sph,
        wavelength=wavelength,
        r_screen=r_screen,
        omega=omega
    )

    # ========== CREATE DETECTOR GRID ==========

    # Grid for continuous probability (higher resolution for smoother display)
    theta_grid = np.linspace(0, np.pi, 400)
    phi_grid = np.linspace(-np.pi, np.pi, 400)
    THETA, PHI = np.meshgrid(theta_grid, phi_grid)

    # ========== SETUP FIGURE ==========

    fig, (ax_photons, ax_continuous) = plt.subplots(1, 2, figsize=(18, 8))
    fig.patch.set_facecolor('#1a1a1a')

    # Lists to accumulate photon detection events
    photon_theta_list = []
    photon_phi_list = []

    # Pre-compute time points
    times = np.linspace(0, T, num_frames)

    # ========== ANIMATION UPDATE FUNCTION ==========

    def update_frame(frame_num):
        """
        Update function for each animation frame.

        1. Computes probability density at current time
        2. Samples new photon detection events from probability distribution
        3. Accumulates detections and displays them as discrete points
        4. Shows continuous probability for comparison
        """
        t = times[frame_num]

        # Compute probability density at current time
        psi, probability = propagator.compute_psi_at_time(THETA, PHI, t)

        # Normalize probability for sampling (must sum to 1)
        prob_flat = probability.flatten()
        prob_normalized = prob_flat / prob_flat.sum()

        # ========== SAMPLE PHOTON DETECTIONS ==========

        # Sample photon detection coordinates from probability distribution
        # This is the quantum measurement process!
        num_photons = photons_per_frame
        sampled_indices = np.random.choice(
            len(prob_flat),
            size=num_photons,
            p=prob_normalized,
            replace=True
        )

        # Convert flat indices back to 2D grid indices
        sampled_rows, sampled_cols = np.unravel_index(
            sampled_indices,
            THETA.shape
        )

        # Get (theta, phi) coordinates of detected photons
        detected_theta = THETA[sampled_rows, sampled_cols]
        detected_phi = PHI[sampled_rows, sampled_cols]

        # Accumulate detections
        photon_theta_list.extend(detected_theta)
        photon_phi_list.extend(detected_phi)

        # ========== UPDATE LEFT PANEL: DISCRETE PHOTONS ==========

        ax_photons.clear()
        ax_photons.set_facecolor('#0d0d0d')

        # Plot accumulated photon detections as scatter points
        if len(photon_theta_list) > 0:
            ax_photons.scatter(
                photon_phi_list,
                photon_theta_list,
                c='cyan',
                s=0.5,
                alpha=0.6,
                edgecolors='none'
            )

        # Styling
        ax_photons.set_xlabel('φ (rad)', color='white', fontsize=12)
        ax_photons.set_ylabel('θ (rad)', color='white', fontsize=12)
        ax_photons.set_title(
            f'Photon Detections (N={len(photon_theta_list)}) at t={t:.3f}s',
            color='white',
            fontsize=14,
            fontweight='bold'
        )
        ax_photons.tick_params(colors='white', labelsize=10)
        ax_photons.set_xlim(-np.pi, np.pi)
        ax_photons.set_ylim(0, np.pi)
        ax_photons.grid(True, alpha=0.2, color='white')

        # ========== UPDATE RIGHT PANEL: CONTINUOUS PROBABILITY ==========

        ax_continuous.clear()
        ax_continuous.set_facecolor('#0d0d0d')

        # Plot continuous probability density
        im = ax_continuous.pcolormesh(
            PHI, THETA, probability,
            cmap='inferno',
            shading='auto'
        )

        # Styling
        ax_continuous.set_xlabel('φ (rad)', color='white', fontsize=12)
        ax_continuous.set_ylabel('θ (rad)', color='white', fontsize=12)
        ax_continuous.set_title(
            f'Continuous Probability Density at t={t:.3f}s',
            color='white',
            fontsize=14,
            fontweight='bold'
        )
        ax_continuous.tick_params(colors='white', labelsize=10)
        ax_continuous.grid(True, alpha=0.2, color='white')

        # Colorbar
        cbar = plt.colorbar(im, ax=ax_continuous)
        cbar.set_label('P(θ,φ)', color='white', fontsize=11)
        cbar.ax.tick_params(colors='white', labelsize=9)

        # Main title
        fig.suptitle(
            'Quantum Measurement: Discrete Photon Events vs Continuous Wave Function',
            color='white',
            fontsize=16,
            fontweight='bold'
        )

        return []

    # ========== CREATE ANIMATION ==========

    print(f"Creating photon counter animation...")
    print(f"Time interval: t ∈ [0, {T:.3f}] seconds")
    print(f"Photons per frame: {photons_per_frame}")
    print(f"Total photons: {num_frames * photons_per_frame}")

    anim = FuncAnimation(
        fig,
        update_frame,
        frames=num_frames,
        interval=interval,
        blit=False,
        repeat=True
    )

    # ========== OPTIONAL: SAVE TO VIDEO ==========

    # Uncomment to export:
    # print("Saving animation to video...")
    # anim.save(
    #     'user-data/outputs/photon_counter.mp4',
    #     writer='ffmpeg',
    #     fps=fps,
    #     dpi=100,
    #     bitrate=2000
    # )

    # ========== SAVE AND DISPLAY ==========

    print("Rendering initial frame...")
    show_or_save(fig, 'photon_counter.png')


if __name__ == '__main__':
    photon_counter_simulation()
