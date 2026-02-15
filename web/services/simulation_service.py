"""
Simulation Service

Wraps physics engines (WavePropagator, relativity functions) for web API
"""
import sys
import json
import numpy as np
from pathlib import Path

# Add parent directories to Python path to import physics modules
physics_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(physics_root))
sys.path.insert(0, str(physics_root / 'quantum_mechanics'))
sys.path.insert(0, str(physics_root / 'relativity'))

from quantum_mechanics.wave_propagator import WavePropagator
from services.plotly_converter import PlotlyConverter


class SimulationService:
    """Service for computing physics simulations and converting to web format"""

    def __init__(self):
        self.converter = PlotlyConverter(dark_theme=True)

    def compute_double_slit(self, params, language='en'):
        """
        Compute double-slit quantum interference simulation

        Args:
            params: Dictionary with simulation parameters
                - wavelength (float): Wavelength in meters
                - slit_separation (float): Separation between slits
                - num_frames (int): Number of animation frames
                - resolution (int): Grid resolution (NxN)
            language: Language code for labels

        Returns:
            List of frame dictionaries with Plotly JSON data
        """
        # Extract and validate parameters with proper type conversion
        try:
            wavelength = float(params.get('wavelength', 0.5))
            slit_separation = float(params.get('slit_separation', 0.4))
            num_frames = int(params.get('num_frames', 60))
            resolution = int(params.get('resolution', 250))
        except (ValueError, TypeError) as e:
            raise ValueError(f"Invalid parameter type: {e}")

        # Validate ranges
        if not (0.1 <= wavelength <= 2.0):
            raise ValueError(f"Wavelength must be between 0.1 and 2.0, got {wavelength}")
        if not (0.1 <= slit_separation <= 1.0):
            raise ValueError(f"Slit separation must be between 0.1 and 1.0, got {slit_separation}")
        if not (10 <= num_frames <= 120):
            raise ValueError(f"Number of frames must be between 10 and 120, got {num_frames}")
        if not (50 <= resolution <= 500):
            raise ValueError(f"Resolution must be between 50 and 500, got {resolution}")

        # Apply caps
        num_frames = min(num_frames, 120)
        resolution = min(resolution, 500)

        # Physics parameters (from original script)
        slit1_sph = (2.0, np.pi/2, -slit_separation/2)
        slit2_sph = (2.0, np.pi/2, slit_separation/2)
        r_screen = 4.0
        omega = 2 * np.pi * 1.0
        T = 2 * np.pi / omega

        # Radial sweep
        r_min = 2.0
        r_max = 4.0

        # Initialize physics engine (UNCHANGED from original)
        propagator = WavePropagator(
            slit1_sph=slit1_sph,
            slit2_sph=slit2_sph,
            wavelength=wavelength,
            r_screen=r_screen,
            omega=omega
        )

        # Grid setup
        theta = np.linspace(0, np.pi, resolution)
        phi = np.linspace(-np.pi, np.pi, resolution)
        THETA, PHI = np.meshgrid(theta, phi)

        # Time and radius arrays
        times = np.linspace(0, T, num_frames)
        radii = np.linspace(r_min, r_max, num_frames)

        # Photon tracking
        photon_theta_list = []
        photon_phi_list = []
        photons_per_frame = 40

        frames = []

        for frame_num in range(num_frames):
            t = times[frame_num]
            r = radii[frame_num]

            # ========== PHYSICS COMPUTATION (UNCHANGED) ==========

            # Compute wave at radius r
            psi_wave, prob_wave = propagator.compute_psi_at_radius(THETA, PHI, r, t)

            # Compute wave at detector screen
            psi_det, prob_det = propagator.compute_psi_at_time(THETA, PHI, t)

            # Cartesian coordinates for 3D plot
            X = r * np.sin(THETA) * np.cos(PHI)
            Y = r * np.sin(THETA) * np.sin(PHI)
            Z = r * np.cos(THETA)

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

            # Get peaks
            peaks = propagator.get_quantum_event_coords(
                prob_det, THETA, PHI, num_peaks=5
            )

            # ========== CONVERT TO PLOTLY (NEW) ==========

            frame_data = {
                'frame_num': frame_num,
                'time': float(t),
                'radius': float(r),
                'plots': {
                    'wavefront_3d': self.converter.create_3d_wavefront(
                        X, Y, Z, psi_wave, r
                    ),
                    'heatmap_2d': self.converter.create_heatmap(
                        THETA, PHI, prob_det
                    ),
                    'photon_scatter': self.converter.create_photon_scatter(
                        photon_phi_list, photon_theta_list,
                        PHI, THETA, prob_det,
                        len(photon_theta_list)
                    ),
                    'info_panel': self.converter.create_info_html(
                        prob_det, peaks, t, r, wavelength,
                        len(photon_theta_list), T, frame_num, num_frames,
                        language
                    )
                },
                'stats': {
                    'max_probability': float(prob_det.max()),
                    'photon_count': len(photon_theta_list),
                    'peak_count': len(peaks)
                }
            }

            frames.append(frame_data)

        return frames

    def compute_spacetime_diagram(self, params, language='en'):
        """
        Compute spacetime diagram (special relativity)

        Args:
            params: Dictionary with simulation parameters
            language: Language code for labels

        Returns:
            Frame data for Plotly rendering
        """
        # TODO: Implement spacetime diagram conversion
        # This will convert relativity/01_spacetime_diagram.py to Plotly
        return {
            'message': 'Spacetime diagram not yet implemented',
            'status': 'pending'
        }

    def compute_lorentz_transformation(self, params, language='en'):
        """
        Compute Lorentz transformation visualization

        Args:
            params: Dictionary with simulation parameters
            language: Language code for labels

        Returns:
            Frame data for Plotly rendering
        """
        # TODO: Implement Lorentz transformation conversion
        return {
            'message': 'Lorentz transformation not yet implemented',
            'status': 'pending'
        }

    def compute_time_dilation(self, params, language='en'):
        """
        Compute time dilation visualization

        Args:
            params: Dictionary with simulation parameters
            language: Language code for labels

        Returns:
            Frame data for Plotly rendering
        """
        # TODO: Implement time dilation conversion
        return {
            'message': 'Time dilation not yet implemented',
            'status': 'pending'
        }

    def get_simulation_metadata(self, slug):
        """
        Get metadata for a simulation (parameter ranges, defaults)

        Args:
            slug: Simulation slug

        Returns:
            Metadata dictionary
        """
        metadata = {
            'double-slit-quantum-interference': {
                'parameters': {
                    'wavelength': {
                        'type': 'float',
                        'min': 0.1,
                        'max': 2.0,
                        'default': 0.5,
                        'step': 0.1,
                        'unit': 'm',
                        'label': {
                            'en': 'Wavelength',
                            'kam': 'Ũtali wa Mawingu',
                            'sw': 'Urefu wa Mawimbi'
                        }
                    },
                    'slit_separation': {
                        'type': 'float',
                        'min': 0.1,
                        'max': 1.0,
                        'default': 0.4,
                        'step': 0.1,
                        'unit': 'm',
                        'label': {
                            'en': 'Slit Separation',
                            'kam': 'Mbaa ya Ndoto',
                            'sw': 'Umbali wa Mianya'
                        }
                    },
                    'num_frames': {
                        'type': 'int',
                        'min': 30,
                        'max': 120,
                        'default': 60,
                        'step': 10,
                        'label': {
                            'en': 'Animation Frames',
                            'kam': 'Mbamba cia Mũthiĩki',
                            'sw': 'Fremu za Uhuishaji'
                        }
                    },
                    'resolution': {
                        'type': 'int',
                        'min': 100,
                        'max': 500,
                        'default': 250,
                        'step': 50,
                        'label': {
                            'en': 'Grid Resolution',
                            'kam': 'Ũkuu wa Grid',
                            'sw': 'Azimio la Gridi'
                        }
                    }
                },
                'computation_time': '10-20 seconds',
                'difficulty': 'intermediate'
            },
            'spacetime-diagram': {
                'parameters': {},
                'computation_time': '5-10 seconds',
                'difficulty': 'beginner'
            },
            'lorentz-transformation': {
                'parameters': {},
                'computation_time': '5-10 seconds',
                'difficulty': 'intermediate'
            },
            'time-dilation': {
                'parameters': {},
                'computation_time': '5-10 seconds',
                'difficulty': 'beginner'
            }
        }

        return metadata.get(slug, {})

    def load_presets(self):
        """
        Load preset configurations from JSON file

        Returns:
            Dictionary of presets by simulation slug
        """
        preset_path = Path(__file__).parent.parent / 'static/data/presets.json'
        try:
            with open(preset_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
        except json.JSONDecodeError as e:
            print(f"Error parsing presets.json: {e}")
            return {}

    def get_preset(self, slug, preset_id):
        """
        Get specific preset configuration by ID

        Args:
            slug: Simulation slug
            preset_id: Preset identifier

        Returns:
            Preset dictionary or None if not found
        """
        presets = self.load_presets()
        simulation_presets = presets.get(slug, {}).get('presets', [])
        for preset in simulation_presets:
            if preset['id'] == preset_id:
                return preset
        return None
