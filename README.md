# Physics Visualizations

Interactive visualizations exploring concepts in special relativity and mathematical foundations.

## Topics Covered

### Special Relativity
| Script | Concept |
|--------|---------|
| `00_power_series_foundations.py` | Taylor series, Euler's formula, Newtonian limits |
| `01_spacetime_diagram.py` | Worldlines, light cones, spacetime coordinates |
| `02_lorentz_transformation.py` | Frame transformations, grid distortion |
| `03_time_dilation.py` | Twin paradox, proper time |
| `04_length_contraction.py` | Moving rods, simultaneity |
| `05_invariant_interval.py` | Spacetime interval, causality |

Additional scripts maybe added from time to time
## Usage

```bash
# Generate static plot
python relativity/01_spacetime_diagram.py

# Interactive mode (opens in browser)
python relativity/03_time_dilation.py -i
```

Outputs are saved to `user-data/outputs/`.

## Requirements

```
numpy>=1.20
matplotlib>=3.5
tornado>=6.5.4
```

Install with:
```bash
pip install numpy matplotlib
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
