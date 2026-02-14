import numpy as np

def get_event_coordinates(slit1_sph, slit2_sph, wavelength, r_screen):
    """
    Input: Slit coordinates (r, theta, phi), wavelength, and screen radius.
    Output: The (theta, phi) coordinates of the maximum probability zones.
    """
    # 1. Convert Slits to Cartesian for distance math
    def to_cartesian(r, theta, phi):
        return np.array([
            r * np.sin(theta) * np.cos(phi),
            r * np.sin(theta) * np.sin(phi),
            r * np.cos(theta)
        ])

    s1 = to_cartesian(*slit1_sph)
    s2 = to_cartesian(*slit2_sph)
    
    # 2. Create a high-resolution grid for the detector screen
    thetas = np.linspace(0, np.pi, 500)
    phis = np.linspace(-np.pi, np.pi, 500)
    THETA, PHI = np.meshgrid(thetas, phis)
    
    # 3. Detector Cartesian Grid
    X = r_screen * np.sin(THETA) * np.cos(PHI)
    Y = r_screen * np.sin(THETA) * np.sin(PHI)
    Z = r_screen * np.cos(THETA)
    
    # 4. The "Plugin" (Green's Function Propagation)
    d1 = np.sqrt((X - s1[0])**2 + (Y - s1[1])**2 + (Z - s1[2])**2)
    d2 = np.sqrt((X - s2[0])**2 + (Y - s2[1])**2 + (Z - s2[2])**2)
    
    # Probability Intensity: I = |psi1 + psi2|^2
    k = 2 * np.pi / wavelength
    intensity = 2 + 2 * np.cos(k * (d1 - d2))
    
    # 5. Extract coordinates of the peaks (Events)
    peak_indices = np.where(intensity > (np.max(intensity) * 0.99))
    event_theta = THETA[peak_indices]
    event_phi = PHI[peak_indices]
    
    return list(zip(event_theta, event_phi))