"""
Geometrically Correct Double-Slit Visualization

Shows the interference pattern on a SPHERICAL detector as it truly is,
not distorted by flat projections.

Key improvements:
- 3D spherical surface (true geometry)
- Equatorial cross-section (φ vs intensity at θ=π/2)
- Wavelength comparison showing unique patterns
- Photon accumulation on actual sphere

Usage:
    python double_slit_spherical_correct.py              # Non-interactive
    python double_slit_spherical_correct.py --interactive # Interactive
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


def spherical_correct_visualization():
    """
    Shows interference on spherical detector with proper geometry.

    Layout:
    - Top-left: 3D sphere with probability (TRUE geometry)
    - Top-right: Equatorial cross-section (intensity vs φ at θ=π/2)
    - Bottom-left: Photon accumulation on 3D sphere
    - Bottom-right: Wavelength comparison (3 different λ values)
    """

    # ========== PHYSICS ==========

    slit1_sph = (2.0, np.pi/2, -0.2)
    slit2_sph = (2.0, np.pi/2, 0.2)
    r_screen = 4.0
    wavelength = 0.5
    omega = 2 * np.pi * 1.0
    T = 2 * np.pi / omega

    # Animation
    num_frames = 60
    photons_per_frame = 50
    fps = 24
    interval = 1000 / fps

    # ========== SETUP ==========

    propagator = WavePropagator(
        slit1_sph=slit1_sph,
        slit2_sph=slit2_sph,
        wavelength=wavelength,
        r_screen=r_screen,
        omega=omega
    )

    # Grid resolution
    theta = np.linspace(0, np.pi, 200)
    phi = np.linspace(-np.pi, np.pi, 200)
    THETA, PHI = np.meshgrid(theta, phi)

    # For equatorial cross-section (θ = π/2 slice)
    theta_eq = np.pi / 2
    phi_slice = np.linspace(-np.pi, np.pi, 500)

    # ========== FIGURE SETUP ==========

    from matplotlib.gridspec import GridSpec
    fig = plt.figure(figsize=(22, 12))
    fig.patch.set_facecolor('#1a1a1a')

    gs = GridSpec(2, 2, figure=fig, hspace=0.28, wspace=0.25,
                  left=0.05, right=0.97, top=0.92, bottom=0.06)

    # Top-left: 3D probability sphere
    ax_3d_prob = fig.add_subplot(gs[0, 0], projection='3d')

    # Top-right: Equatorial cross-section
    ax_equator = fig.add_subplot(gs[0, 1])

    # Bottom-left: 3D photon sphere
    ax_3d_photons = fig.add_subplot(gs[1, 0], projection='3d')

    # Bottom-right: Wavelength comparison
    ax_wavelength = fig.add_subplot(gs[1, 1])

    # State
    photon_theta_list = []
    photon_phi_list = []
    times = np.linspace(0, T, num_frames)

    # Pre-compute wavelength comparison patterns (STATIC)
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
        # Compute pattern at equator
        theta_slice = np.full_like(phi_slice, theta_eq)
        phi_grid_slice = phi_slice[:, np.newaxis]
        theta_grid_slice = theta_slice[:, np.newaxis]

        _, prob_slice = prop_temp.compute_psi_at_time(theta_grid_slice, phi_grid_slice, 0)
        wavelength_patterns[wl] = prob_slice.flatten()

    # ========== ANIMATION ==========

    def update_frame(frame_num):
        nonlocal photon_theta_list, photon_phi_list

        # Loop reset
        if frame_num == 0:
            photon_theta_list = []
            photon_phi_list = []

        t = times[frame_num]

        # Compute current wave function
        psi, prob = propagator.compute_psi_at_time(THETA, PHI, t)

        # Convert to Cartesian for 3D plotting
        R = r_screen
        X = R * np.sin(THETA) * np.cos(PHI)
        Y = R * np.sin(THETA) * np.sin(PHI)
        Z = R * np.cos(THETA)

        # ========== TOP-LEFT: 3D PROBABILITY SPHERE ==========

        ax_3d_prob.clear()
        ax_3d_prob.set_facecolor('#0a0a0a')

        # Normalize probability for colormap
        vmin, vmax = prob.min(), prob.max()
        if vmax > vmin:
            norm_prob = (prob - vmin) / (vmax - vmin)
        else:
            norm_prob = np.zeros_like(prob)

        colors_prob = cm.inferno(norm_prob)

        ax_3d_prob.plot_surface(
            X, Y, Z,
            facecolors=colors_prob,
            shade=False,
            antialiased=False,
            rstride=6,
            cstride=6
        )

        ax_3d_prob.set_title(
            f'Probability on Spherical Detector\nt={t:.3f}s | True Geometry',
            color='white', fontsize=11, fontweight='bold', pad=10
        )
        ax_3d_prob.set_xlabel('X (m)', color='white', fontsize=9)
        ax_3d_prob.set_ylabel('Y (m)', color='white', fontsize=9)
        ax_3d_prob.set_zlabel('Z (m)', color='white', fontsize=9)
        ax_3d_prob.tick_params(colors='white', labelsize=7)
        ax_3d_prob.view_init(elev=15, azim=45)

        lim = R * 1.1
        ax_3d_prob.set_xlim(-lim, lim)
        ax_3d_prob.set_ylim(-lim, lim)
        ax_3d_prob.set_zlim(-lim, lim)

        # Dark panes
        ax_3d_prob.xaxis.pane.fill = False
        ax_3d_prob.yaxis.pane.fill = False
        ax_3d_prob.zaxis.pane.fill = False
        ax_3d_prob.xaxis.pane.set_edgecolor('#333333')
        ax_3d_prob.yaxis.pane.set_edgecolor('#333333')
        ax_3d_prob.zaxis.pane.set_edgecolor('#333333')
        ax_3d_prob.grid(color='gray', alpha=0.2, linewidth=0.5)

        # ========== TOP-RIGHT: EQUATORIAL CROSS-SECTION ==========

        ax_equator.clear()
        ax_equator.set_facecolor('#0a0a0a')

        # Extract probability at equator (θ = π/2)
        # Find index closest to θ = π/2
        theta_eq_idx = np.argmin(np.abs(theta - theta_eq))
        prob_equator = prob[:, theta_eq_idx]

        # Plot intensity vs φ along equator
        ax_equator.plot(
            phi, prob_equator,
            color='cyan',
            linewidth=2.5,
            label=f'λ={wavelength}m (current)'
        )
        ax_equator.fill_between(
            phi, 0, prob_equator,
            color='cyan',
            alpha=0.3
        )

        # Mark slit positions
        slit1_phi = slit1_sph[2]
        slit2_phi = slit2_sph[2]

        ymax = prob_equator.max() if prob_equator.max() > 0 else 1.0
        ax_equator.axvline(slit1_phi, color='red', linestyle='--',
                          linewidth=1.5, alpha=0.5, label='Slit 1')
        ax_equator.axvline(slit2_phi, color='red', linestyle='--',
                          linewidth=1.5, alpha=0.5, label='Slit 2')

        ax_equator.set_xlabel('φ (rad) - Azimuthal Angle',
                             color='white', fontsize=10)
        ax_equator.set_ylabel('Probability Density',
                             color='white', fontsize=10)
        ax_equator.set_title(
            f'Equatorial Cross-Section (θ=π/2 slice)\nInterference Pattern Along Equator',
            color='white', fontsize=11, fontweight='bold'
        )
        ax_equator.tick_params(colors='white', labelsize=8)
        ax_equator.grid(True, alpha=0.2, color='white', linewidth=0.5)
        ax_equator.legend(loc='upper right', fontsize=8,
                         facecolor='#1a1a1a', edgecolor='gray')
        ax_equator.set_xlim(-np.pi, np.pi)
        ax_equator.set_ylim(0, ymax * 1.1)

        # ========== BOTTOM-LEFT: 3D PHOTON SPHERE ==========

        # Sample photons
        prob_flat = prob.flatten()
        prob_normalized = prob_flat / prob_flat.sum()

        sampled_indices = np.random.choice(
            len(prob_flat),
            size=photons_per_frame,
            p=prob_normalized,
            replace=True
        )

        sampled_rows, sampled_cols = np.unravel_index(sampled_indices, THETA.shape)
        detected_theta = THETA[sampled_rows, sampled_cols]
        detected_phi = PHI[sampled_rows, sampled_cols]

        photon_theta_list.extend(detected_theta)
        photon_phi_list.extend(detected_phi)

        ax_3d_photons.clear()
        ax_3d_photons.set_facecolor('#0a0a0a')

        # Convert photon positions to 3D Cartesian
        if len(photon_theta_list) > 0:
            photon_x = R * np.sin(photon_theta_list) * np.cos(photon_phi_list)
            photon_y = R * np.sin(photon_theta_list) * np.sin(photon_phi_list)
            photon_z = R * np.cos(photon_theta_list)

            ax_3d_photons.scatter(
                photon_x, photon_y, photon_z,
                c='cyan',
                s=2.0,
                alpha=0.6,
                edgecolors='none'
            )

        # Draw faint sphere wireframe for reference
        u = np.linspace(0, 2 * np.pi, 20)
        v = np.linspace(0, np.pi, 20)
        x_sphere = R * np.outer(np.cos(u), np.sin(v))
        y_sphere = R * np.outer(np.sin(u), np.sin(v))
        z_sphere = R * np.outer(np.ones(np.size(u)), np.cos(v))

        ax_3d_photons.plot_wireframe(
            x_sphere, y_sphere, z_sphere,
            color='gray',
            alpha=0.1,
            linewidth=0.3
        )

        ax_3d_photons.set_title(
            f'Quantum Detections on Sphere\nN={len(photon_theta_list)} photons',
            color='white', fontsize=11, fontweight='bold', pad=10
        )
        ax_3d_photons.set_xlabel('X (m)', color='white', fontsize=9)
        ax_3d_photons.set_ylabel('Y (m)', color='white', fontsize=9)
        ax_3d_photons.set_zlabel('Z (m)', color='white', fontsize=9)
        ax_3d_photons.tick_params(colors='white', labelsize=7)
        ax_3d_photons.view_init(elev=15, azim=45)
        ax_3d_photons.set_xlim(-lim, lim)
        ax_3d_photons.set_ylim(-lim, lim)
        ax_3d_photons.set_zlim(-lim, lim)

        # Dark panes
        ax_3d_photons.xaxis.pane.fill = False
        ax_3d_photons.yaxis.pane.fill = False
        ax_3d_photons.zaxis.pane.fill = False
        ax_3d_photons.xaxis.pane.set_edgecolor('#333333')
        ax_3d_photons.yaxis.pane.set_edgecolor('#333333')
        ax_3d_photons.zaxis.pane.set_edgecolor('#333333')
        ax_3d_photons.grid(color='gray', alpha=0.2, linewidth=0.5)

        # ========== BOTTOM-RIGHT: WAVELENGTH COMPARISON ==========

        ax_wavelength.clear()
        ax_wavelength.set_facecolor('#0a0a0a')

        # Plot pre-computed patterns for different wavelengths
        colors_wl = ['#ff6b6b', '#4ecdc4', '#ffe66d']

        for i, (wl, pattern) in enumerate(wavelength_patterns.items()):
            # Normalize each pattern
            pattern_norm = pattern / pattern.max() if pattern.max() > 0 else pattern

            ax_wavelength.plot(
                phi_slice, pattern_norm,
                color=colors_wl[i],
                linewidth=2.0,
                label=f'λ={wl}m',
                alpha=0.9
            )

        # Highlight current wavelength
        ax_wavelength.axhline(0, color='white', linewidth=0.5, alpha=0.3)

        ax_wavelength.set_xlabel('φ (rad) - Azimuthal Angle',
                                color='white', fontsize=10)
        ax_wavelength.set_ylabel('Normalized Probability',
                                color='white', fontsize=10)
        ax_wavelength.set_title(
            'Wavelength Uniqueness\nEach λ produces unique interference pattern',
            color='white', fontsize=11, fontweight='bold'
        )
        ax_wavelength.tick_params(colors='white', labelsize=8)
        ax_wavelength.grid(True, alpha=0.2, color='white', linewidth=0.5)
        ax_wavelength.legend(loc='upper right', fontsize=9,
                           facecolor='#1a1a1a', edgecolor='gray')
        ax_wavelength.set_xlim(-np.pi, np.pi)
        ax_wavelength.set_ylim(-0.05, 1.1)

        # Add annotation
        ax_wavelength.text(
            0.02, 0.95,
            'Fringe spacing ∝ λ\nSmaller λ → more fringes',
            transform=ax_wavelength.transAxes,
            color='white',
            fontsize=8,
            verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='black',
                     edgecolor='gray', alpha=0.7)
        )

        # Main title
        fig.suptitle(
            'Spherically-Correct Double-Slit Interference | Detector is a SPHERE, not a plane',
            color='white',
            fontsize=13,
            fontweight='bold'
        )

        return []

    # ========== CREATE ANIMATION ==========

    print("Creating geometrically-correct spherical visualization...")
    print(f"Detector: Spherical shell at r={r_screen}m")
    print(f"Equatorial cross-section shows true interference along θ=π/2")
    print(f"Wavelength comparison demonstrates uniqueness")

    anim = FuncAnimation(
        fig,
        update_frame,
        frames=num_frames,
        interval=interval,
        blit=False,
        repeat=True
    )

    print("Rendering...")
    show_or_save(fig, 'double_slit_spherical_correct.png')


if __name__ == '__main__':
    spherical_correct_visualization()
