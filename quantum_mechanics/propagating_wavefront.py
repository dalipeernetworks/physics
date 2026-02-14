"""
Propagating Wavefront Visualization for Quantum Double-Slit

Demonstrates classical wave propagation alongside quantum measurement pattern.
Shows how the wave function evolves as it expands from the slit plane (r=2.0m)
to the detector screen (r=4.0m).

Features:
- LEFT panel: Expanding 3D spherical wavefront showing Re(Ψ)
- RIGHT panel: Accumulated photon detections at detector (quantum)
- Synchronized time evolution showing wave-particle duality
- Automatic loop reset to prevent photon accumulation bug

Usage:
    python propagating_wavefront.py              # Non-interactive (saves PNG)
    python propagating_wavefront.py --interactive # Interactive mode (browser)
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


def propagating_wavefront_simulation():
    """
    Hybrid visualization: Expanding classical wavefront + quantum photon pattern.

    Shows two synchronized views:
    - LEFT: 3D spherical shell with expanding wavefront (r grows from 2.0 to 4.0m)
    - RIGHT: 2D interference pattern with accumulated photon detections

    Demonstrates wave-particle duality: the wave propagates continuously,
    but measurements are discrete quantum events.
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

    # Animation parameters
    num_frames = 100
    photons_per_frame = 30  # Fewer for clarity in hybrid view
    fps = 20
    interval = 1000 / fps

    # Radial sweep parameters
    r_min = 2.0  # Start at slit plane
    r_max = 4.0  # End at detector

    # ========== INITIALIZE PROPAGATOR ==========

    propagator = WavePropagator(
        slit1_sph=slit1_sph,
        slit2_sph=slit2_sph,
        wavelength=wavelength,
        r_screen=r_screen,
        omega=omega
    )

    # ========== CREATE DETECTOR GRID ==========

    # Moderate resolution for performance (two panels)
    theta = np.linspace(0, np.pi, 300)
    phi = np.linspace(-np.pi, np.pi, 300)
    THETA, PHI = np.meshgrid(theta, phi)

    # ========== SETUP FIGURE ==========

    fig = plt.figure(figsize=(20, 9))
    fig.patch.set_facecolor('#1a1a1a')  # Dark theme background

    # LEFT: 3D expanding wavefront
    ax_wavefront = fig.add_subplot(121, projection='3d')

    # RIGHT: 2D interference pattern (photons)
    ax_pattern = fig.add_subplot(122)

    # Photon accumulation lists (reset each loop)
    photon_theta_list = []
    photon_phi_list = []

    # Pre-compute animation parameters
    times = np.linspace(0, T, num_frames)
    radii = np.linspace(r_min, r_max, num_frames)

    # ========== ANIMATION UPDATE FUNCTION ==========

    def update_frame(frame_num):
        """
        Update function for each animation frame.

        KEY FEATURE: Detects loop reset and clears accumulated photons
        to fix the infinite accumulation bug.

        1. Compute expanding wavefront at radius r(frame)
        2. Render 3D spherical surface colored by Re(Ψ)
        3. Compute final pattern at detector r=4.0m
        4. Sample and accumulate photon detections
        5. Reset on loop (frame_num == 0)
        """

        # ========== LOOP RESET LOGIC ==========
        # FIX: Clear accumulated photons when animation loops
        nonlocal photon_theta_list, photon_phi_list

        if frame_num == 0:
            photon_theta_list = []
            photon_phi_list = []

        # Current time and radius
        t = times[frame_num]
        r = radii[frame_num]

        # ========== LEFT PANEL: EXPANDING WAVEFRONT ==========

        # Compute wave at expanding radius
        psi_wave, prob_wave = propagator.compute_psi_at_radius(THETA, PHI, r, t)

        # Convert to Cartesian for 3D surface plotting
        X = r * np.sin(THETA) * np.cos(PHI)
        Y = r * np.sin(THETA) * np.sin(PHI)
        Z = r * np.cos(THETA)

        ax_wavefront.clear()
        ax_wavefront.set_facecolor('#0d0d0d')

        # VISUALIZATION CHOICE: Show Re(Ψ) to see classical wave oscillations
        # Alternative: Show |Ψ| for amplitude only
        wave_field = np.real(psi_wave)  # Real part shows phase structure

        # Normalize for colormap
        vmin, vmax = wave_field.min(), wave_field.max()
        if vmax > vmin:
            norm_field = (wave_field - vmin) / (vmax - vmin)
        else:
            norm_field = np.zeros_like(wave_field)

        # Apply RdBu colormap (red=positive, blue=negative)
        # This clearly shows wave crests and troughs
        colors = cm.RdBu(norm_field)

        # Plot 3D surface
        surf = ax_wavefront.plot_surface(
            X, Y, Z,
            facecolors=colors,
            shade=False,
            antialiased=True,
            rstride=6,  # Decimation for performance
            cstride=6
        )

        # 3D plot styling
        ax_wavefront.set_title(
            f'Expanding Wavefront: r={r:.2f}m, t={t:.3f}s\n'
            f'Re(Ψ) - Classical Wave Propagation',
            color='white',
            fontsize=13,
            fontweight='bold',
            pad=15
        )
        ax_wavefront.set_xlabel('X (m)', color='white', fontsize=11)
        ax_wavefront.set_ylabel('Y (m)', color='white', fontsize=11)
        ax_wavefront.set_zlabel('Z (m)', color='white', fontsize=11)
        ax_wavefront.tick_params(colors='white', labelsize=9)

        # Fixed viewing angle
        ax_wavefront.view_init(elev=20, azim=45)

        # Fixed axis limits (important for animation consistency)
        lim = r_max * 1.1
        ax_wavefront.set_xlim(-lim, lim)
        ax_wavefront.set_ylim(-lim, lim)
        ax_wavefront.set_zlim(-lim, lim)

        # Dark theme 3D axes
        ax_wavefront.xaxis.pane.fill = False
        ax_wavefront.yaxis.pane.fill = False
        ax_wavefront.zaxis.pane.fill = False
        ax_wavefront.xaxis.pane.set_edgecolor('gray')
        ax_wavefront.yaxis.pane.set_edgecolor('gray')
        ax_wavefront.zaxis.pane.set_edgecolor('gray')
        ax_wavefront.grid(color='gray', alpha=0.3)

        # ========== RIGHT PANEL: QUANTUM PHOTON PATTERN ==========

        # Compute probability at detector
        psi_det, prob_det = propagator.compute_psi_at_time(THETA, PHI, t)

        # Sample new photon detections
        prob_flat = prob_det.flatten()
        prob_normalized = prob_flat / prob_flat.sum()

        num_photons = photons_per_frame
        sampled_indices = np.random.choice(
            len(prob_flat),
            size=num_photons,
            p=prob_normalized,
            replace=True
        )

        sampled_rows, sampled_cols = np.unravel_index(
            sampled_indices,
            THETA.shape
        )

        detected_theta = THETA[sampled_rows, sampled_cols]
        detected_phi = PHI[sampled_rows, sampled_cols]

        # Accumulate detections
        photon_theta_list.extend(detected_theta)
        photon_phi_list.extend(detected_phi)

        ax_pattern.clear()
        ax_pattern.set_facecolor('#0d0d0d')

        # Plot accumulated photons as scatter
        if len(photon_theta_list) > 0:
            ax_pattern.scatter(
                photon_phi_list,
                photon_theta_list,
                c='cyan',
                s=0.8,
                alpha=0.7,
                edgecolors='none'
            )

        # Overlay faint continuous probability contours for reference
        ax_pattern.contour(
            PHI, THETA, prob_det,
            levels=8,
            colors='yellow',
            alpha=0.15,
            linewidths=0.5
        )

        # Styling
        ax_pattern.set_xlabel('φ (rad)', color='white', fontsize=12)
        ax_pattern.set_ylabel('θ (rad)', color='white', fontsize=12)
        ax_pattern.set_title(
            f'Quantum Detections at r={r_screen:.1f}m\n'
            f'N={len(photon_theta_list)} photons',
            color='white',
            fontsize=13,
            fontweight='bold'
        )
        ax_pattern.tick_params(colors='white', labelsize=10)
        ax_pattern.set_xlim(-np.pi, np.pi)
        ax_pattern.set_ylim(0, np.pi)
        ax_pattern.grid(True, alpha=0.2, color='white')

        # Main title
        fig.suptitle(
            'Wave-Particle Duality: Classical Propagation + Quantum Detection',
            color='white',
            fontsize=15,
            fontweight='bold'
        )

        return []

    # ========== CREATE ANIMATION ==========

    print(f"Creating propagating wavefront animation...")
    print(f"Radius sweep: r ∈ [{r_min}, {r_max}] meters")
    print(f"Time interval: t ∈ [0, {T:.3f}] seconds")
    print(f"Animation loops with automatic reset")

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
    #     'user-data/outputs/propagating_wavefront.mp4',
    #     writer='ffmpeg',
    #     fps=fps,
    #     dpi=100,
    #     bitrate=2000
    # )

    # ========== SAVE AND DISPLAY ==========

    print("Rendering initial frame...")
    show_or_save(fig, 'propagating_wavefront.png')


if __name__ == '__main__':
    propagating_wavefront_simulation()
