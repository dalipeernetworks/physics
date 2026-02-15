"""
Matplotlib to Plotly Converter Service

Converts matplotlib plotting calls to Plotly JSON for web rendering
"""
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots


class PlotlyConverter:
    """Converts matplotlib visualizations to Plotly JSON"""

    def __init__(self, dark_theme=True):
        """
        Initialize converter

        Args:
            dark_theme: Use dark theme (matches matplotlib dark theme)
        """
        self.dark_theme = dark_theme
        self.bg_color = '#1a1a1a' if dark_theme else '#ffffff'
        self.plot_bg_color = '#0a0a0a' if dark_theme else '#f8f8f8'
        self.text_color = 'white' if dark_theme else 'black'
        self.grid_color = 'rgba(255,255,255,0.15)' if dark_theme else 'rgba(0,0,0,0.1)'

    def create_3d_wavefront(self, X, Y, Z, psi_wave, r, title=None):
        """
        Convert matplotlib 3D surface to Plotly Surface

        Args:
            X, Y, Z: Meshgrid coordinates
            psi_wave: Complex wave function
            r: Radius for title
            title: Custom title

        Returns:
            Plotly JSON string
        """
        wave_field = np.real(psi_wave)

        # Normalize for colorscale
        vmin, vmax = wave_field.min(), wave_field.max()
        if vmax > vmin:
            norm_field = (wave_field - vmin) / (vmax - vmin)
        else:
            norm_field = np.zeros_like(wave_field)

        fig = go.Figure(data=[
            go.Surface(
                x=X,
                y=Y,
                z=Z,
                surfacecolor=wave_field,
                colorscale='RdBu',
                showscale=False,
                hoverinfo='skip',
                lighting=dict(
                    ambient=0.6,
                    diffuse=0.8,
                    specular=0.2,
                    roughness=0.5
                ),
                contours=dict(
                    x=dict(highlight=False),
                    y=dict(highlight=False),
                    z=dict(highlight=False)
                )
            )
        ])

        fig.update_layout(
            scene=dict(
                xaxis=dict(
                    title='X',
                    backgroundcolor=self.plot_bg_color,
                    gridcolor=self.grid_color,
                    showbackground=True,
                    color=self.text_color
                ),
                yaxis=dict(
                    title='Y',
                    backgroundcolor=self.plot_bg_color,
                    gridcolor=self.grid_color,
                    showbackground=True,
                    color=self.text_color
                ),
                zaxis=dict(
                    title='Z',
                    backgroundcolor=self.plot_bg_color,
                    gridcolor=self.grid_color,
                    showbackground=True,
                    color=self.text_color
                ),
                bgcolor=self.plot_bg_color,
                camera=dict(
                    eye=dict(x=1.5, y=1.5, z=1.2)
                )
            ),
            paper_bgcolor=self.bg_color,
            plot_bgcolor=self.plot_bg_color,
            font=dict(color=self.text_color),
            margin=dict(l=0, r=0, t=40, b=0),
            title=dict(
                text=title or f'Wavefront: r={r:.2f}m | Re(Ψ)',
                font=dict(size=14, color=self.text_color)
            )
        )

        return fig.to_json()

    def create_heatmap(self, theta, phi, probability, title=None):
        """
        Convert matplotlib pcolormesh to Plotly Heatmap

        Args:
            theta: Theta coordinates (2D grid)
            phi: Phi coordinates (2D grid)
            probability: Probability density P(θ,φ)
            title: Custom title

        Returns:
            Plotly JSON string
        """
        max_prob = probability.max()

        fig = go.Figure(data=[
            go.Heatmap(
                x=phi[0, :],  # Extract 1D phi values
                y=theta[:, 0],  # Extract 1D theta values
                z=probability,
                colorscale='inferno',
                showscale=True,
                colorbar=dict(
                    title=dict(
                        text='P(θ,φ)',
                        font=dict(color=self.text_color)
                    ),
                    tickfont=dict(color=self.text_color)
                ),
                hovertemplate='φ: %{x:.3f}<br>θ: %{y:.3f}<br>P: %{z:.2e}<extra></extra>'
            )
        ])

        fig.update_layout(
            xaxis=dict(
                title='φ (rad)',
                gridcolor=self.grid_color,
                color=self.text_color
            ),
            yaxis=dict(
                title='θ (rad)',
                gridcolor=self.grid_color,
                color=self.text_color
            ),
            paper_bgcolor=self.bg_color,
            plot_bgcolor=self.plot_bg_color,
            font=dict(color=self.text_color),
            title=dict(
                text=title or f'Probability Density (Max: {max_prob:.2e})',
                font=dict(size=14, color=self.text_color)
            ),
            margin=dict(l=60, r=60, t=60, b=60)
        )

        return fig.to_json()

    def create_photon_scatter(self, phi_list, theta_list, phi_grid, theta_grid, prob_det, photon_count, title=None):
        """
        Convert matplotlib scatter + contour to Plotly

        Args:
            phi_list: List of photon phi coordinates
            theta_list: List of photon theta coordinates
            phi_grid: Grid phi coordinates for contour
            theta_grid: Grid theta coordinates for contour
            prob_det: Probability density for contour
            photon_count: Total photon count
            title: Custom title

        Returns:
            Plotly JSON string
        """
        # Create contour for reference
        contour = go.Contour(
            x=phi_grid[0, :],
            y=theta_grid[:, 0],
            z=prob_det,
            showscale=False,
            contours=dict(
                coloring='none',
                showlabels=False
            ),
            line=dict(
                color='yellow',
                width=0.5
            ),
            opacity=0.12,
            hoverinfo='skip'
        )

        # Create scatter for photons
        scatter = go.Scatter(
            x=phi_list,
            y=theta_list,
            mode='markers',
            marker=dict(
                color='cyan',
                size=2,
                opacity=0.8,
                line=dict(width=0)
            ),
            hoverinfo='skip',
            name='Photon Detections'
        )

        fig = go.Figure(data=[contour, scatter])

        fig.update_layout(
            xaxis=dict(
                title='φ (rad)',
                range=[-np.pi, np.pi],
                gridcolor=self.grid_color,
                color=self.text_color
            ),
            yaxis=dict(
                title='θ (rad)',
                range=[0, np.pi],
                gridcolor=self.grid_color,
                color=self.text_color
            ),
            paper_bgcolor=self.bg_color,
            plot_bgcolor=self.plot_bg_color,
            font=dict(color=self.text_color),
            title=dict(
                text=title or f'Quantum Detections: N={photon_count}',
                font=dict(size=14, color=self.text_color)
            ),
            showlegend=False,
            margin=dict(l=60, r=20, t=60, b=60)
        )

        return fig.to_json()

    def create_info_html(self, prob_det, peaks, t, r, wavelength, photon_count, T, frame_num, num_frames, language='en'):
        """
        Create info panel HTML

        Args:
            prob_det: Probability density grid
            peaks: List of (theta, phi) peak coordinates
            t: Current time
            r: Current radius
            wavelength: Wavelength
            photon_count: Number of detected photons
            T: Period
            frame_num: Current frame number
            num_frames: Total frames
            language: Language code

        Returns:
            HTML string
        """
        # Translations
        translations = {
            'en': {
                'title': 'QUANTUM INTERFERENCE',
                'time': 'Time',
                'radius': 'Radius',
                'wavelength': 'Wavelength',
                'photons': 'Photons',
                'peaks': 'Top 5 Peaks',
                'peak': 'Peak',
                'frame': 'Frame'
            },
            'kam': {
                'title': 'MWAKO WA QUANTUM',
                'time': 'Ĩthĩ',
                'radius': 'Mbaa',
                'wavelength': 'Ũtali wa Mawingu',
                'photons': 'Matui',
                'peaks': 'Ndũnyi 5 cia Kĩthitũ',
                'peak': 'Kĩthitũ',
                'frame': 'Mbamba'
            },
            'sw': {
                'title': 'MWINGILIANO WA QUANTUM',
                'time': 'Muda',
                'radius': 'Eneo',
                'wavelength': 'Urefu wa Mawimbi',
                'photons': 'Fotoni',
                'peaks': 'Vilele 5 Vya Juu',
                'peak': 'Kilele',
                'frame': 'Fremu'
            }
        }

        t_dict = translations.get(language, translations['en'])

        html = f"""
        <div style="font-family: monospace; color: {self.text_color}; background: {self.bg_color};
                    padding: 20px; border-radius: 8px; border: 1px solid #444;">
            <div style="text-align: center; font-weight: bold; font-size: 16px;
                        border-bottom: 2px solid #666; padding-bottom: 10px; margin-bottom: 15px;">
                {t_dict['title']}
            </div>

            <div style="line-height: 1.8;">
                <div><strong>{t_dict['time']}:</strong> t = {t:.3f}s ({t/T*100:.0f}%)</div>
                <div><strong>{t_dict['radius']}:</strong> r = {r:.2f}m</div>
                <div><strong>{t_dict['wavelength']}:</strong> λ = {wavelength:.2f}m</div>
                <div><strong>{t_dict['photons']}:</strong> N = {photon_count}</div>
            </div>

            <div style="margin-top: 20px; border-top: 2px solid #666; padding-top: 10px;">
                <div style="font-weight: bold; margin-bottom: 8px;">{t_dict['peaks']}</div>
        """

        if len(peaks) >= 5:
            for i, (th, ph) in enumerate(peaks[:5], 1):
                theta_deg = np.degrees(th)
                phi_deg = np.degrees(ph)

                # Get probability at peak
                theta = np.linspace(0, np.pi, prob_det.shape[0])
                phi = np.linspace(-np.pi, np.pi, prob_det.shape[1])
                theta_idx = np.argmin(np.abs(theta - th))
                phi_idx = np.argmin(np.abs(phi - ph))
                peak_prob = prob_det[phi_idx, theta_idx]

                html += f"""
                <div style="margin: 8px 0; padding: 8px; background: rgba(255,255,255,0.05); border-radius: 4px;">
                    <div><strong>{t_dict['peak']} {i}:</strong></div>
                    <div style="padding-left: 10px;">
                        θ={theta_deg:6.1f}° φ={phi_deg:+6.1f}°<br>
                        P={peak_prob:.2e}
                    </div>
                </div>
                """
        else:
            html += "<div>Computing peaks...</div>"

        html += f"""
            </div>

            <div style="margin-top: 15px; text-align: center; border-top: 2px solid #666; padding-top: 10px;">
                {t_dict['frame']}: {frame_num+1}/{num_frames}
            </div>
        </div>
        """

        return html
