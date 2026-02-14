"""
Wave Propagator for Time-Evolving Double-Slit Interference

This module implements the physics engine for computing time-dependent
quantum wave propagation through two slits on a spherical detector screen.

Uses the Spherical Helmholtz Green's function:
    G(r,r',t) = exp(ik|r-r'| - iωt) / |r-r'|

The total wave function is the superposition from both slits:
    Ψ_total(r,t) = Ψ₁(r,t) + Ψ₂(r,t)

Probability density:
    P(θ,φ,t) = |Ψ_total|²
"""

import numpy as np
from scipy.ndimage import maximum_filter


class WavePropagator:
    """
    Time-evolving quantum wave propagator for double-slit interference.

    Computes wave function evolution on a spherical detector screen using
    Green's function propagation from two point sources (slits).
    """

    def __init__(self, slit1_sph, slit2_sph, wavelength, r_screen, omega):
        """
        Initialize the wave propagator with slit positions and physics parameters.

        Parameters
        ----------
        slit1_sph : tuple of (r, theta, phi)
            Position of first slit in spherical coordinates (meters, radians)
        slit2_sph : tuple of (r, theta, phi)
            Position of second slit in spherical coordinates (meters, radians)
        wavelength : float
            Wavelength of the quantum wave (meters)
        r_screen : float
            Radius of the detector screen (meters)
        omega : float
            Angular frequency of the wave (rad/s)
        """
        self.wavelength = wavelength
        self.r_screen = r_screen
        self.omega = omega
        self.k = 2 * np.pi / wavelength  # Wavenumber

        # Convert slit positions to Cartesian for distance calculations
        self.slit1_cart = self.spherical_to_cartesian(*slit1_sph)
        self.slit2_cart = self.spherical_to_cartesian(*slit2_sph)

    def green_function(self, r_point, r_source, t):
        """
        Compute the time-dependent Spherical Helmholtz Green's function.

        G(r,r',t) = exp(i(k|r-r'| - ωt)) / |r-r'|

        Parameters
        ----------
        r_point : ndarray of shape (..., 3)
            Detector point positions in Cartesian coordinates
        r_source : ndarray of shape (3,)
            Source (slit) position in Cartesian coordinates
        t : float
            Time (seconds)

        Returns
        -------
        ndarray of complex
            Complex wave amplitude at detector points
        """
        # Compute distance from source to each detector point
        # Handle broadcasting for arbitrary grid shapes
        distance = np.linalg.norm(r_point - r_source, axis=-1)

        # Avoid division by zero (though shouldn't happen for r_screen != r_slit)
        distance = np.maximum(distance, 1e-10)

        # Phase: k*|r-r'| - ω*t
        phase = self.k * distance - self.omega * t

        # Green's function: exp(i*phase) / distance
        return np.exp(1j * phase) / distance

    def compute_psi_at_radius(self, theta_grid, phi_grid, r, t):
        """
        Compute wave function at arbitrary radius r and time t.

        This extends compute_psi_at_time() to support arbitrary radii,
        enabling visualization of wave propagation between slit plane
        and detector screen.

        Parameters
        ----------
        theta_grid : ndarray of shape (M, N)
            Theta coordinates (radians)
        phi_grid : ndarray of shape (M, N)
            Phi coordinates (radians)
        r : float
            Radius of observation shell (meters)
        t : float
            Time (seconds)

        Returns
        -------
        psi_total : ndarray of complex, shape (M, N)
            Complex wave function Ψ_total = Ψ₁ + Ψ₂
        probability : ndarray of float, shape (M, N)
            Probability density P = |Ψ_total|²
        """
        # Convert detector grid from spherical to Cartesian at radius r
        X = r * np.sin(theta_grid) * np.cos(phi_grid)
        Y = r * np.sin(theta_grid) * np.sin(phi_grid)
        Z = r * np.cos(theta_grid)

        # Stack into shape (M, N, 3) for vectorized distance calculation
        r_detector = np.stack([X, Y, Z], axis=-1)

        # Compute wave from each slit
        psi1 = self.green_function(r_detector, self.slit1_cart, t)
        psi2 = self.green_function(r_detector, self.slit2_cart, t)

        # Superposition
        psi_total = psi1 + psi2

        # Probability density
        probability = np.abs(psi_total) ** 2

        return psi_total, probability

    def compute_psi_at_time(self, theta_grid, phi_grid, t):
        """
        Compute the total wave function at time t on the detector grid.

        This is a convenience wrapper around compute_psi_at_radius()
        using the default detector radius self.r_screen.

        Parameters
        ----------
        theta_grid : ndarray of shape (M, N)
            Theta coordinates of detector grid (radians)
        phi_grid : ndarray of shape (M, N)
            Phi coordinates of detector grid (radians)
        t : float
            Time (seconds)

        Returns
        -------
        psi_total : ndarray of complex, shape (M, N)
            Complex wave function Ψ_total = Ψ₁ + Ψ₂
        probability : ndarray of float, shape (M, N)
            Probability density P = |Ψ_total|²
        """
        return self.compute_psi_at_radius(theta_grid, phi_grid, self.r_screen, t)

    def get_quantum_event_coords(self, probability_grid, theta_grid, phi_grid, num_peaks=5):
        """
        Extract (θ, φ) coordinates of the top N probability maxima.

        Uses local maximum filtering to find peaks, then returns the
        coordinates of the highest probability "events" (hot zones).

        Parameters
        ----------
        probability_grid : ndarray of shape (M, N)
            Probability density P(θ, φ)
        theta_grid : ndarray of shape (M, N)
            Theta coordinates (radians)
        phi_grid : ndarray of shape (M, N)
            Phi coordinates (radians)
        num_peaks : int, optional
            Number of top peaks to return (default: 5)

        Returns
        -------
        list of tuples
            [(θ₁, φ₁), (θ₂, φ₂), ...] sorted by probability (highest first)
        """
        # Find local maxima using maximum filter
        # A point is a local max if it equals the max in its neighborhood
        neighborhood_size = 10
        local_max_filter = maximum_filter(probability_grid, size=neighborhood_size)
        local_maxima = (probability_grid == local_max_filter)

        # Also require peaks to be above a threshold to avoid noise
        threshold = 0.5 * np.max(probability_grid)
        local_maxima = local_maxima & (probability_grid > threshold)

        # Extract indices of local maxima
        indices = np.where(local_maxima)

        # Get probability values at these peaks
        peak_probs = probability_grid[indices]

        # Sort by probability (descending) and take top N
        sorted_idx = np.argsort(peak_probs)[::-1][:num_peaks]

        # Extract (theta, phi) coordinates
        peak_coords = [
            (theta_grid[indices[0][i], indices[1][i]],
             phi_grid[indices[0][i], indices[1][i]])
            for i in sorted_idx
        ]

        return peak_coords

    def _grid_to_cartesian(self, theta_grid, phi_grid):
        """
        Convert detector grid from spherical to Cartesian coordinates.

        Parameters
        ----------
        theta_grid : ndarray of shape (M, N)
            Theta angles (radians)
        phi_grid : ndarray of shape (M, N)
            Phi angles (radians)

        Returns
        -------
        X, Y, Z : ndarrays of shape (M, N)
            Cartesian coordinates at radius r_screen
        """
        r = self.r_screen
        X = r * np.sin(theta_grid) * np.cos(phi_grid)
        Y = r * np.sin(theta_grid) * np.sin(phi_grid)
        Z = r * np.cos(theta_grid)
        return X, Y, Z

    @staticmethod
    def spherical_to_cartesian(r, theta, phi):
        """
        Convert a single point from spherical to Cartesian coordinates.

        Parameters
        ----------
        r : float
            Radius
        theta : float
            Polar angle (radians, 0 to π)
        phi : float
            Azimuthal angle (radians, -π to π)

        Returns
        -------
        ndarray of shape (3,)
            Cartesian coordinates [x, y, z]
        """
        x = r * np.sin(theta) * np.cos(phi)
        y = r * np.sin(theta) * np.sin(phi)
        z = r * np.cos(theta)
        return np.array([x, y, z])
