"""
Print Peak Coordinates from Double-Slit Interference Pattern

Demonstrates the coordinate extraction functionality by computing and
displaying the (θ, φ) coordinates of the top 5 probability peaks at
different time points.

This fulfills the deliverable: "A printout of the (θ, φ) coordinates
for the first 5 probability peaks."
"""

import numpy as np
from wave_propagator import WavePropagator


def print_peak_coordinates():
    """
    Compute and print peak coordinates at several time points.

    Shows how the peak locations stabilize as the wave propagates
    from the slits to the detector screen.
    """

    print("=" * 70)
    print("QUANTUM EVENT COORDINATES: Double-Slit Interference")
    print("=" * 70)
    print()

    # ========== SETUP PROPAGATOR ==========

    # Test case from TASK.md
    slit1_sph = (2.0, np.pi/2, -0.2)
    slit2_sph = (2.0, np.pi/2, 0.2)

    wavelength = 0.5  # meters
    r_screen = 4.0  # meters
    omega = 2 * np.pi * 1.0  # rad/s
    T = 2 * np.pi / omega  # Period

    propagator = WavePropagator(
        slit1_sph=slit1_sph,
        slit2_sph=slit2_sph,
        wavelength=wavelength,
        r_screen=r_screen,
        omega=omega
    )

    print(f"Configuration:")
    print(f"  Slit 1: r={slit1_sph[0]:.1f}m, θ={slit1_sph[1]:.3f}rad, φ={slit1_sph[2]:.3f}rad")
    print(f"  Slit 2: r={slit2_sph[0]:.1f}m, θ={slit2_sph[1]:.3f}rad, φ={slit2_sph[2]:.3f}rad")
    print(f"  Detector: r={r_screen:.1f}m")
    print(f"  Wavelength: λ={wavelength:.3f}m")
    print(f"  Period: T={T:.3f}s")
    print()

    # ========== CREATE DETECTOR GRID ==========

    theta = np.linspace(0, np.pi, 500)
    phi = np.linspace(-np.pi, np.pi, 500)
    THETA, PHI = np.meshgrid(theta, phi)

    # ========== COMPUTE PEAKS AT DIFFERENT TIMES ==========

    # Time points to sample
    time_points = [0.0, T/4, T/2, 3*T/4]

    for t in time_points:
        print("-" * 70)
        print(f"Time: t = {t:.3f}s (t/T = {t/T:.2f})")
        print("-" * 70)

        # Compute wave function and probability
        psi, probability = propagator.compute_psi_at_time(THETA, PHI, t)

        # Extract top 5 peaks
        peaks = propagator.get_quantum_event_coords(
            probability, THETA, PHI, num_peaks=5
        )

        # Print peak coordinates
        print(f"\nTop 5 Probability Peaks:")
        print()

        if len(peaks) > 0:
            for i, (th, ph) in enumerate(peaks, 1):
                theta_deg = np.degrees(th)
                phi_deg = np.degrees(ph)

                # Also compute probability at this peak
                # Find closest grid point
                theta_idx = np.argmin(np.abs(theta - th))
                phi_idx = np.argmin(np.abs(phi - ph))
                peak_prob = probability[phi_idx, theta_idx]

                print(f"  Peak {i}:")
                print(f"    θ = {th:.4f} rad = {theta_deg:7.2f}°")
                print(f"    φ = {ph:+.4f} rad = {phi_deg:+7.2f}°")
                print(f"    P = {peak_prob:.4e}")
                print()
        else:
            print("  No distinct peaks detected")
            print()

    print("=" * 70)
    print()

    # ========== ADDITIONAL ANALYSIS ==========

    print("Analysis:")
    print()

    # Check symmetry
    t = 0.0
    psi, probability = propagator.compute_psi_at_time(THETA, PHI, t)
    peaks = propagator.get_quantum_event_coords(probability, THETA, PHI, num_peaks=10)

    print("Symmetry Check (at t=0):")
    print("  The pattern should be symmetric about φ=0")
    print("  Peaks near equator (θ≈π/2) as slits are at equatorial plane")
    print()

    theta_vals = [th for th, ph in peaks]
    phi_vals = [ph for th, ph in peaks]

    print(f"  Mean θ: {np.mean(theta_vals):.4f} rad ({np.degrees(np.mean(theta_vals)):.2f}°)")
    print(f"  Expected: π/2 = {np.pi/2:.4f} rad (90.00°)")
    print()
    print(f"  Mean |φ|: {np.mean(np.abs(phi_vals)):.4f} rad ({np.degrees(np.mean(np.abs(phi_vals))):.2f}°)")
    print(f"  Std φ: ±{np.std(phi_vals):.4f} rad (±{np.degrees(np.std(phi_vals)):.2f}°)")
    print()

    print("=" * 70)


if __name__ == '__main__':
    print_peak_coordinates()
