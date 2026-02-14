"""
Complete Double-Slit Story: From Slits to Detector

Shows the FULL wave propagation journey:
1. At the slits (r=2.0m) - Source of waves
2. Propagating through space (r=2.0→4.0m) - Wave expansion
3. At the detector (r=4.0m) - Final interference pattern

Plus cross-sections, photon accumulation, and wavelength comparison.

Usage:
    python double_slit_complete_story.py              # Non-interactive
    python double_slit_complete_story.py --interactive # Interactive
"""

import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from plot_config import plt, show_or_save

from mpl_toolkits.mplot3d import Axes3D
from matplotlib import cm
from matplotlib.animation import FuncAnimation
from wave_propagator import WavePropagator


def complete_double_slit_story():
    """
    Complete visualization showing slits, propagation, and detection.

    Layout (2×3 grid):
    Top row:    [Slit Plane] [Propagating] [Detector Plane]
    Bottom row: [Equatorial] [Photons]     [Wavelengths]
    """

    # ========== PHYSICS ==========

    slit1_sph = (2.0, np.pi/2, -0.2)
    slit2_sph = (2.0, np.pi/2, 0.2)
    r_slit = 2.0
    r_screen = 4.0
    wavelength = 0.5
    omega = 2 * np.pi * 1.0
    T = 2 * np.pi / omega

    # Animation
    num_frames = 60
    photons_per_frame = 40
    fps = 24
    interval = 1000 / fps

    r_min = 2.0
    r_max = 4.0

    # ========== SETUP ==========

    propagator = WavePropagator(
        slit1_sph=slit1_sph,
        slit2_sph=slit2_sph,
        wavelength=wavelength,
        r_screen=r_screen,
        omega=omega
    )

    # Grid
    theta = np.linspace(0, np.pi, 180)
    phi = np.linspace(-np.pi, np.pi, 180)
    THETA, PHI = np.meshgrid(theta, phi)

    # For cross-section
    theta_eq = np.pi / 2
    phi_slice = np.linspace(-np.pi, np.pi, 400)

    # ========== FIGURE: 2×3 GRID ==========

    from matplotlib.gridspec import GridSpec
    fig = plt.figure(figsize=(24, 10))
    fig.patch.set_facecolor('#1a1a1a')

    gs = GridSpec(2, 3, figure=fig, hspace=0.30, wspace=0.22,
                  left=0.04, right=0.98, top=0.92, bottom=0.06)

    # Top row: Slit → Propagating → Detector
    ax_slit = fig.add_subplot(gs[0, 0], projection='3d')
    ax_propagating = fig.add_subplot(gs[0, 1], projection='3d')
    ax_detector = fig.add_subplot(gs[0, 2], projection='3d')

    # Bottom row: Equatorial, Photons, Wavelengths
    ax_equator = fig.add_subplot(gs[1, 0])
    ax_photons = fig.add_subplot(gs[1, 1])
    ax_wavelengths = fig.add_subplot(gs[1, 2])

    # State
    photon_theta_list = []
    photon_phi_list = []
    times = np.linspace(0, T, num_frames)
    radii = np.linspace(r_min, r_max, num_frames)

    # Pre-compute wavelength patterns
    wavelengths_compare = [0.3, 0.5, 0.8]
    wavelength_patterns = {}

    for wl in wavelengths_compare:
        prop_temp = WavePropagator(
            slit1_sph=slit1_sph,
            slit2_sph=slit2_sph,
            wavelength=wl,
            r_screen=r_screen,
            omega=omega
        )
        theta_slice = np.full_like(phi_slice, theta_eq)
        phi_grid_slice = phi_slice[:, np.newaxis]
        theta_grid_slice = theta_slice[:, np.newaxis]
        _, prob_slice = prop_temp.compute_psi_at_time(theta_grid_slice, phi_grid_slice, 0)
        wavelength_patterns[wl] = prob_slice.flatten()

    # ========== HELPER: 3D SPHERE PLOT ==========

    def plot_3d_sphere(ax, psi, prob, r, t, title, show_slits=False):
        """Helper to plot probability on 3D sphere."""
        ax.clear()
        ax.set_facecolor('#0a0a0a')

        # Cartesian conversion
        X = r * np.sin(THETA) * np.cos(PHI)
        Y = r * np.sin(THETA) * np.sin(PHI)
        Z = r * np.cos(THETA)

        # Choose what to display
        if "Re(Ψ)" in title:
            # Show wave amplitude
            field = np.real(psi)
            vmin, vmax = field.min(), field.max()
            if vmax > vmin:
                norm_field = (field - vmin) / (vmax - vmin)
            else:
                norm_field = np.zeros_like(field)
            colors = cm.RdBu(norm_field)
        else:
            # Show probability
            vmin, vmax = prob.min(), prob.max()
            if vmax > vmin:
                norm_prob = (prob - vmin) / (vmax - vmin)
            else:
                norm_prob = np.zeros_like(prob)
            colors = cm.inferno(norm_prob)

        # Plot surface
        ax.plot_surface(
            X, Y, Z,
            facecolors=colors,
            shade=False,
            antialiased=False,
            rstride=7,
            cstride=7
        )

        # Mark slit positions if requested
        if show_slits:
            # Convert slit positions to Cartesian
            slit1_x = r * np.sin(slit1_sph[1]) * np.cos(slit1_sph[2])
            slit1_y = r * np.sin(slit1_sph[1]) * np.sin(slit1_sph[2])
            slit1_z = r * np.cos(slit1_sph[1])

            slit2_x = r * np.sin(slit2_sph[1]) * np.cos(slit2_sph[2])
            slit2_y = r * np.sin(slit2_sph[1]) * np.sin(slit2_sph[2])
            slit2_z = r * np.cos(slit2_sph[1])

            ax.scatter([slit1_x, slit2_x], [slit1_y, slit2_y], [slit1_z, slit2_z],
                      color='red', s=100, marker='*', edgecolors='yellow',
                      linewidths=2, label='Slits')

        # Styling
        ax.set_title(title, color='white', fontsize=10, fontweight='bold', pad=8)
        ax.set_xlabel('X', color='white', fontsize=8)
        ax.set_ylabel('Y', color='white', fontsize=8)
        ax.set_zlabel('Z', color='white', fontsize=8)
        ax.tick_params(colors='white', labelsize=7)
        ax.view_init(elev=15, azim=45)

        lim = r * 1.15
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_zlim(-lim, lim)

        # Dark panes
        ax.xaxis.pane.fill = False
        ax.yaxis.pane.fill = False
        ax.zaxis.pane.fill = False
        ax.xaxis.pane.set_edgecolor('#333333')
        ax.yaxis.pane.set_edgecolor('#333333')
        ax.zaxis.pane.set_edgecolor('#333333')
        ax.grid(color='gray', alpha=0.2, linewidth=0.5)

        if show_slits:
            ax.legend(loc='upper right', fontsize=7, facecolor='#1a1a1a')

    # ========== ANIMATION ==========

    def update_frame(frame_num):
        nonlocal photon_theta_list, photon_phi_list

        if frame_num == 0:
            photon_theta_list = []
            photon_phi_list = []

        t = times[frame_num]
        r_current = radii[frame_num]

        # Compute at three radii
        psi_slit, prob_slit = propagator.compute_psi_at_radius(THETA, PHI, r_slit, t)
        psi_propagating, prob_propagating = propagator.compute_psi_at_radius(THETA, PHI, r_current, t)
        psi_detector, prob_detector = propagator.compute_psi_at_time(THETA, PHI, t)

        # ========== TOP-LEFT: AT THE SLITS ==========
        plot_3d_sphere(
            ax_slit, psi_slit, prob_slit, r_slit, t,
            f'At Slit Plane\nr={r_slit:.1f}m | Source of Waves',
            show_slits=True
        )

        # ========== TOP-MIDDLE: PROPAGATING ==========
        plot_3d_sphere(
            ax_propagating, psi_propagating, prob_propagating, r_current, t,
            f'Propagating Wavefront\nr={r_current:.2f}m | Re(Ψ) Expansion'
        )

        # ========== TOP-RIGHT: AT DETECTOR ==========
        plot_3d_sphere(
            ax_detector, psi_detector, prob_detector, r_screen, t,
            f'At Detector Screen\nr={r_screen:.1f}m | Interference Pattern'
        )

        # ========== BOTTOM-LEFT: EQUATORIAL CROSS-SECTION ==========

        ax_equator.clear()
        ax_equator.set_facecolor('#0a0a0a')

        # Extract at equator
        theta_eq_idx = np.argmin(np.abs(theta - theta_eq))
        prob_eq_slit = prob_slit[:, theta_eq_idx]
        prob_eq_propagating = prob_propagating[:, theta_eq_idx]
        prob_eq_detector = prob_detector[:, theta_eq_idx]

        # Plot all three
        ax_equator.plot(phi, prob_eq_slit, color='red', linewidth=1.5,
                       alpha=0.6, label=f'At slits (r={r_slit:.1f}m)')
        ax_equator.plot(phi, prob_eq_propagating, color='cyan', linewidth=2.0,
                       label=f'Propagating (r={r_current:.2f}m)')
        ax_equator.plot(phi, prob_eq_detector, color='yellow', linewidth=1.5,
                       alpha=0.7, linestyle='--', label=f'At detector (r={r_screen:.1f}m)')

        # Mark slits
        ax_equator.axvline(slit1_sph[2], color='red', linestyle=':', linewidth=1.0, alpha=0.5)
        ax_equator.axvline(slit2_sph[2], color='red', linestyle=':', linewidth=1.0, alpha=0.5)

        ax_equator.set_xlabel('φ (rad) - Azimuthal Angle', color='white', fontsize=9)
        ax_equator.set_ylabel('Probability Density', color='white', fontsize=9)
        ax_equator.set_title('Equatorial Cross-Section (θ=π/2)\nEvolution from Slits to Detector',
                            color='white', fontsize=10, fontweight='bold')
        ax_equator.tick_params(colors='white', labelsize=8)
        ax_equator.grid(True, alpha=0.2, color='white', linewidth=0.5)
        ax_equator.legend(loc='upper right', fontsize=7, facecolor='#1a1a1a', edgecolor='gray')
        ax_equator.set_xlim(-np.pi, np.pi)

        max_prob = max(prob_eq_detector.max(), prob_eq_propagating.max(), prob_eq_slit.max())
        ax_equator.set_ylim(0, max_prob * 1.1 if max_prob > 0 else 1.0)

        # ========== BOTTOM-MIDDLE: PHOTON ACCUMULATION ==========

        # Sample photons
        prob_flat = prob_detector.flatten()
        prob_normalized = prob_flat / prob_flat.sum()

        sampled_indices = np.random.choice(
            len(prob_flat), size=photons_per_frame,
            p=prob_normalized, replace=True
        )

        sampled_rows, sampled_cols = np.unravel_index(sampled_indices, THETA.shape)
        detected_theta = THETA[sampled_rows, sampled_cols]
        detected_phi = PHI[sampled_rows, sampled_cols]

        photon_theta_list.extend(detected_theta)
        photon_phi_list.extend(detected_phi)

        ax_photons.clear()
        ax_photons.set_facecolor('#0a0a0a')

        # 2D scatter plot (cleaner than 3D for photons)
        if len(photon_theta_list) > 0:
            ax_photons.scatter(
                photon_phi_list, photon_theta_list,
                c='cyan', s=1.5, alpha=0.7, edgecolors='none'
            )

        # Faint reference contours
        ax_photons.contour(PHI, THETA, prob_detector, levels=6,
                          colors='yellow', alpha=0.12, linewidths=0.5)

        ax_photons.set_xlabel('φ (rad)', color='white', fontsize=9)
        ax_photons.set_ylabel('θ (rad)', color='white', fontsize=9)
        ax_photons.set_title(f'Quantum Detections\nN={len(photon_theta_list)} photons',
                            color='white', fontsize=10, fontweight='bold')
        ax_photons.tick_params(colors='white', labelsize=8)
        ax_photons.set_xlim(-np.pi, np.pi)
        ax_photons.set_ylim(0, np.pi)
        ax_photons.grid(True, alpha=0.15, color='white', linewidth=0.5)

        # ========== BOTTOM-RIGHT: WAVELENGTH COMPARISON ==========

        ax_wavelengths.clear()
        ax_wavelengths.set_facecolor('#0a0a0a')

        colors_wl = ['#ff6b6b', '#4ecdc4', '#ffe66d']

        for i, (wl, pattern) in enumerate(wavelength_patterns.items()):
            pattern_norm = pattern / pattern.max() if pattern.max() > 0 else pattern
            ax_wavelengths.plot(phi_slice, pattern_norm, color=colors_wl[i],
                               linewidth=2.0, label=f'λ={wl}m', alpha=0.9)

        ax_wavelengths.set_xlabel('φ (rad)', color='white', fontsize=9)
        ax_wavelengths.set_ylabel('Normalized Probability', color='white', fontsize=9)
        ax_wavelengths.set_title('Wavelength Uniqueness\nEach λ → Unique Pattern',
                                color='white', fontsize=10, fontweight='bold')
        ax_wavelengths.tick_params(colors='white', labelsize=8)
        ax_wavelengths.grid(True, alpha=0.2, color='white', linewidth=0.5)
        ax_wavelengths.legend(loc='upper right', fontsize=8, facecolor='#1a1a1a', edgecolor='gray')
        ax_wavelengths.set_xlim(-np.pi, np.pi)
        ax_wavelengths.set_ylim(-0.05, 1.1)

        # Annotation
        ax_wavelengths.text(
            0.02, 0.95,
            'Fringe spacing ∝ λ\n'
            'Smaller λ → tighter fringes\n'
            'Larger λ → wider fringes',
            transform=ax_wavelengths.transAxes,
            color='white', fontsize=7,
            verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='black', edgecolor='gray', alpha=0.7)
        )

        # Main title
        fig.suptitle(
            f'Complete Double-Slit Story: Slits → Propagation → Detection | t={t:.3f}s',
            color='white', fontsize=12, fontweight='bold'
        )

        return []

    # ========== CREATE ANIMATION ==========

    print("Creating complete double-slit story visualization...")
    print(f"Shows: Slit plane → Propagating wavefront → Detector screen")
    print(f"Plus: Equatorial cross-section, photon accumulation, wavelength comparison")

    anim = FuncAnimation(
        fig, update_frame, frames=num_frames,
        interval=interval, blit=False, repeat=True
    )

    print("Rendering...")
    show_or_save(fig, 'double_slit_complete_story.png')


if __name__ == '__main__':
    complete_double_slit_story()
