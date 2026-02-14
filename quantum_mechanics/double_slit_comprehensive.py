"""
Comprehensive Quantum Double-Slit Visualization

Combines all double-slit visualizations into one optimized display:
- Expanding 3D wavefront showing classical wave propagation
- 2D probability heatmap (clear, unobstructed)
- Discrete photon accumulation pattern
- Live peak coordinates and statistics

Optimized for smooth, responsive animation with clear visual hierarchy.

Usage:
    python double_slit_comprehensive.py              # Non-interactive (saves PNG)
    python double_slit_comprehensive.py --interactive # Interactive mode (browser)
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


def comprehensive_double_slit():
    """
    All-in-one double-slit visualization with optimized performance.

    Layout (2x2 grid):
    - Top-left: 3D expanding wavefront (Re(Ψ))
    - Top-right: 2D probability heatmap (clean, no bars)
    - Bottom-left: Accumulated photon detections
    - Bottom-right: Peak coordinates and wave info
    """

    # ========== OPTIMIZED PARAMETERS ==========

    # Physics
    slit1_sph = (2.0, np.pi/2, -0.2)
    slit2_sph = (2.0, np.pi/2, 0.2)
    r_screen = 4.0
    wavelength = 0.5
    omega = 2 * np.pi * 1.0
    T = 2 * np.pi / omega

    # Animation (optimized for snappiness)
    num_frames = 60  # Reduced from 100 for faster animation
    photons_per_frame = 40  # Slightly more per frame since fewer frames
    fps = 24  # Increased from 20 for smoother feel
    interval = 1000 / fps

    # Radial sweep
    r_min = 2.0
    r_max = 4.0

    # ========== INITIALIZE ==========

    propagator = WavePropagator(
        slit1_sph=slit1_sph,
        slit2_sph=slit2_sph,
        wavelength=wavelength,
        r_screen=r_screen,
        omega=omega
    )

    # Optimized grid resolution (250x250 for speed)
    theta = np.linspace(0, np.pi, 250)
    phi = np.linspace(-np.pi, np.pi, 250)
    THETA, PHI = np.meshgrid(theta, phi)

    # ========== SETUP FIGURE (2x2 GRID) ==========

    fig = plt.figure(figsize=(22, 12))
    fig.patch.set_facecolor('#1a1a1a')

    # Create 2x2 subplot grid with adjusted spacing
    from matplotlib.gridspec import GridSpec
    gs = GridSpec(2, 2, figure=fig, hspace=0.25, wspace=0.25,
                  left=0.05, right=0.97, top=0.94, bottom=0.06)

    # Top-left: 3D expanding wavefront
    ax_3d = fig.add_subplot(gs[0, 0], projection='3d')

    # Top-right: 2D heatmap (NO COLORBAR to prevent squeezing)
    ax_heatmap = fig.add_subplot(gs[0, 1])

    # Bottom-left: Photon scatter
    ax_photons = fig.add_subplot(gs[1, 0])

    # Bottom-right: Info panel
    ax_info = fig.add_subplot(gs[1, 1])
    ax_info.axis('off')

    # State
    photon_theta_list = []
    photon_phi_list = []
    times = np.linspace(0, T, num_frames)
    radii = np.linspace(r_min, r_max, num_frames)

    # ========== ANIMATION FUNCTION ==========

    def update_frame(frame_num):
        """Optimized update with minimal recomputation."""

        nonlocal photon_theta_list, photon_phi_list

        # Loop reset
        if frame_num == 0:
            photon_theta_list = []
            photon_phi_list = []

        t = times[frame_num]
        r = radii[frame_num]
        progress = frame_num / num_frames  # 0 to 1

        # ========== TOP-LEFT: 3D WAVEFRONT ==========

        psi_wave, prob_wave = propagator.compute_psi_at_radius(THETA, PHI, r, t)

        X = r * np.sin(THETA) * np.cos(PHI)
        Y = r * np.sin(THETA) * np.sin(PHI)
        Z = r * np.cos(THETA)

        ax_3d.clear()
        ax_3d.set_facecolor('#0a0a0a')

        # Re(Ψ) for wave structure
        wave_field = np.real(psi_wave)
        vmin, vmax = wave_field.min(), wave_field.max()

        if vmax > vmin:
            norm_field = (wave_field - vmin) / (vmax - vmin)
        else:
            norm_field = np.zeros_like(wave_field)

        colors = cm.RdBu(norm_field)

        # Plot with aggressive decimation for speed
        ax_3d.plot_surface(
            X, Y, Z,
            facecolors=colors,
            shade=False,
            antialiased=False,  # Disable for speed
            rstride=8,  # More aggressive decimation
            cstride=8
        )

        # Minimal styling
        ax_3d.set_title(
            f'Wavefront: r={r:.2f}m | Re(Ψ)',
            color='white', fontsize=12, fontweight='bold', pad=10
        )
        ax_3d.set_xlabel('X', color='white', fontsize=10)
        ax_3d.set_ylabel('Y', color='white', fontsize=10)
        ax_3d.set_zlabel('Z', color='white', fontsize=10)
        ax_3d.tick_params(colors='white', labelsize=8)
        ax_3d.view_init(elev=20, azim=45)

        lim = r_max * 1.1
        ax_3d.set_xlim(-lim, lim)
        ax_3d.set_ylim(-lim, lim)
        ax_3d.set_zlim(-lim, lim)

        # Dark 3D panes
        ax_3d.xaxis.pane.fill = False
        ax_3d.yaxis.pane.fill = False
        ax_3d.zaxis.pane.fill = False
        ax_3d.xaxis.pane.set_edgecolor('#333333')
        ax_3d.yaxis.pane.set_edgecolor('#333333')
        ax_3d.zaxis.pane.set_edgecolor('#333333')
        ax_3d.grid(color='gray', alpha=0.2, linewidth=0.5)

        # ========== TOP-RIGHT: 2D HEATMAP (CLEAN) ==========

        psi_det, prob_det = propagator.compute_psi_at_time(THETA, PHI, t)

        ax_heatmap.clear()
        ax_heatmap.set_facecolor('#0a0a0a')

        # Clear heatmap with NO colorbar (to prevent squeezing)
        im = ax_heatmap.pcolormesh(
            PHI, THETA, prob_det,
            cmap='inferno',
            shading='auto',
            vmin=0,
            vmax=prob_det.max()
        )

        # Add text annotation for scale instead of colorbar
        max_prob = prob_det.max()
        ax_heatmap.text(
            0.02, 0.98,
            f'Max P: {max_prob:.2e}',
            transform=ax_heatmap.transAxes,
            color='white',
            fontsize=9,
            verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='black', alpha=0.6)
        )

        ax_heatmap.set_xlabel('φ (rad)', color='white', fontsize=11)
        ax_heatmap.set_ylabel('θ (rad)', color='white', fontsize=11)
        ax_heatmap.set_title(
            'Probability Density P(θ,φ)',
            color='white', fontsize=12, fontweight='bold'
        )
        ax_heatmap.tick_params(colors='white', labelsize=9)
        ax_heatmap.grid(True, alpha=0.15, color='white', linewidth=0.5)

        # ========== BOTTOM-LEFT: PHOTON SCATTER ==========

        # Sample photons
        prob_flat = prob_det.flatten()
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

        ax_photons.clear()
        ax_photons.set_facecolor('#0a0a0a')

        if len(photon_theta_list) > 0:
            ax_photons.scatter(
                photon_phi_list,
                photon_theta_list,
                c='cyan',
                s=1.0,
                alpha=0.8,
                edgecolors='none'
            )

        # Faint reference contours
        ax_photons.contour(
            PHI, THETA, prob_det,
            levels=6,
            colors='yellow',
            alpha=0.12,
            linewidths=0.5
        )

        ax_photons.set_xlabel('φ (rad)', color='white', fontsize=11)
        ax_photons.set_ylabel('θ (rad)', color='white', fontsize=11)
        ax_photons.set_title(
            f'Quantum Detections: N={len(photon_theta_list)}',
            color='white', fontsize=12, fontweight='bold'
        )
        ax_photons.tick_params(colors='white', labelsize=9)
        ax_photons.set_xlim(-np.pi, np.pi)
        ax_photons.set_ylim(0, np.pi)
        ax_photons.grid(True, alpha=0.15, color='white', linewidth=0.5)

        # ========== BOTTOM-RIGHT: INFO PANEL ==========

        ax_info.clear()
        ax_info.axis('off')

        # Get top 5 peaks
        peaks = propagator.get_quantum_event_coords(
            prob_det, THETA, PHI, num_peaks=5
        )

        # Build info text
        info_text = "━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        info_text += "  QUANTUM INTERFERENCE\n"
        info_text += "━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

        info_text += f"Time:       t = {t:.3f}s ({t/T*100:.0f}%)\n"
        info_text += f"Radius:     r = {r:.2f}m\n"
        info_text += f"Wavelength: λ = {wavelength:.2f}m\n"
        info_text += f"Photons:    N = {len(photon_theta_list)}\n\n"

        info_text += "━━━ Top 5 Peaks ━━━\n\n"

        if len(peaks) >= 5:
            for i, (th, ph) in enumerate(peaks[:5], 1):
                theta_deg = np.degrees(th)
                phi_deg = np.degrees(ph)

                # Get probability at peak
                theta_idx = np.argmin(np.abs(theta - th))
                phi_idx = np.argmin(np.abs(phi - ph))
                peak_prob = prob_det[phi_idx, theta_idx]

                info_text += f"Peak {i}:\n"
                info_text += f"  θ={theta_deg:6.1f}° φ={phi_deg:+6.1f}°\n"
                info_text += f"  P={peak_prob:.2e}\n\n"
        else:
            info_text += "Computing peaks...\n"

        info_text += "━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        info_text += f"Frame: {frame_num+1}/{num_frames}"

        ax_info.text(
            0.05, 0.95,
            info_text,
            fontsize=10,
            color='white',
            family='monospace',
            verticalalignment='top',
            transform=ax_info.transAxes,
            bbox=dict(boxstyle='round', facecolor='#1a1a1a',
                     edgecolor='gray', alpha=0.9, pad=1.0)
        )

        # Main title
        fig.suptitle(
            'Double-Slit Quantum Interference: Wave-Particle Duality',
            color='white',
            fontsize=14,
            fontweight='bold'
        )

        return []

    # ========== CREATE ANIMATION ==========

    print("Creating comprehensive double-slit visualization...")
    print(f"Optimized: {num_frames} frames @ {fps} fps")
    print(f"Grid resolution: 250×250")
    print(f"Radius: {r_min}m → {r_max}m")

    anim = FuncAnimation(
        fig,
        update_frame,
        frames=num_frames,
        interval=interval,
        blit=False,
        repeat=True
    )

    # ========== OUTPUT ==========

    print("Rendering...")
    show_or_save(fig, 'double_slit_comprehensive.png')


if __name__ == '__main__':
    comprehensive_double_slit()
