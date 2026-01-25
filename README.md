# Physics Visualizations

Interactive visualizations exploring concepts in special relativity and mathematical foundations.

## Topics Covered

### Special Relativity (Python Scripts)
| Script | Concept |
|--------|---------|
| `00_power_series_foundations.py` | Taylor series, Euler's formula, Newtonian limits |
| `01_spacetime_diagram.py` | Worldlines, light cones, spacetime coordinates |
| `02_lorentz_transformation.py` | Frame transformations, grid distortion |
| `03_time_dilation.py` | Twin paradox, proper time |
| `04_length_contraction.py` | Moving rods, simultaneity |
| `05_invariant_interval.py` | Spacetime interval, causality |
| `06_four_vectors_mechanics.py` | Four-momentum, energy-momentum relations, relativistic collisions |
| `07_curved_spacetime_intro.py` | Introduction to general relativity, geodesics, gravitational time dilation |
| `08_schwarzschild_black_hole.py` | Schwarzschild solution, event horizon, photon sphere, Penrose diagrams |
| `09_gps_relativity.py` | GPS satellite corrections, special and general relativistic effects |

### Advanced Topics (Jupyter Notebooks)
| Notebook | Concept |
|----------|---------|
| `10_minkowski_diagrams.ipynb` | Deep dive into Minkowski geometry, hyperbolic rotations, light cones |
| `11_lorentz_group.ipynb` | Group theory, Lorentz transformations, Lie algebra, tensor introduction |
| `12_tensors_spacetime.ipynb` | Metric tensor, covariant derivatives, Christoffel symbols, curvature tensors, Einstein equations |
| `13_particle_physics_relativity.ipynb` | Center-of-mass frame, LHC collisions, pair production, cosmic ray muons |
| `14_twin_paradox_acceleration.ipynb` | Detailed twin paradox resolution, proper time, acceleration, Doppler shifts |
| `15_electromagnetic_fields_relativity.ipynb` | Electromagnetic tensor, field transformations, Maxwell's equations in tensor form |
## Usage

### Python Scripts
```bash
# Generate static plots
python relativity/01_spacetime_diagram.py

# All scripts save outputs to user-data/outputs/
python relativity/06_four_vectors_mechanics.py
```

### Jupyter Notebooks
```bash
# Launch Jupyter and open any notebook
jupyter notebook relativity/10_minkowski_diagrams.ipynb

# Or use JupyterLab
jupyter lab
```

Outputs are saved to `user-data/outputs/`.

## Requirements

### Core dependencies
```
numpy>=1.20
matplotlib>=3.5
scipy>=1.17.0
tornado>=6.5.4
```

### For Jupyter notebooks
```
jupyter>=1.0.0
ipywidgets>=8.0.0
sympy>=1.12
```

Install with:
```bash
# For Python scripts only
pip install numpy matplotlib scipy

# For full experience including notebooks
pip install -r requirements.txt
```

## Project Structure

```
physics/
├── plot_config.py          # Shared matplotlib configuration
├── relativity/             # Special relativity visualizations
└── user-data/outputs/      # Generated plots
```

## License

MIT

---

<sub>This project was developed with assistance from GitHub Copilot & Claude Code.</sub>
