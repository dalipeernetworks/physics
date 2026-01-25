"""
Matplotlib backend configuration helper.

Import this at the top of your plotting scripts to automatically
configure matplotlib for the current environment.

Usage:
    from plot_config import plt, is_interactive, show_or_save
    
    # Your plotting code...
    fig, ax = plt.subplots()
    ax.plot(...)
    
    # At the end, call show_or_save to handle display/saving
    show_or_save(fig, 'output.png')

Command-line usage:
    python script.py              # Non-interactive (saves to file)
    python script.py --interactive # Interactive mode (opens in browser)
    python script.py -i           # Short form
"""
import os
import sys
import argparse
from pathlib import Path

def _parse_interactive_flag():
    """Check if --interactive or -i flag was passed."""
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('-i', '--interactive', action='store_true', 
                        help='Run in interactive mode (opens in browser)')
    args, _ = parser.parse_known_args()
    return args.interactive

# Check for interactive flag BEFORE importing matplotlib
_interactive_requested = _parse_interactive_flag()

def _configure_matplotlib():
    """Configure matplotlib backend based on environment and flags."""
    import matplotlib
    
    if _interactive_requested:
        # Use WebAgg for browser-based interactivity
        matplotlib.use('WebAgg')
        matplotlib.rcParams['webagg.open_in_browser'] = False
        matplotlib.rcParams['webagg.port'] = 8988
        return True
    else:
        # Use non-interactive Agg backend
        matplotlib.use('Agg')
        return False

# Configure before importing pyplot
is_interactive = _configure_matplotlib()

import matplotlib.pyplot as plt

# Default output directory
OUTPUT_DIR = Path(__file__).parent.parent / 'user-data' / 'outputs'


def show_or_save(fig=None, filename='plot.png', output_dir=None):
    """
    Show the plot interactively or save to file based on mode.
    
    Args:
        fig: matplotlib figure (optional, uses current figure if None)
        filename: output filename for non-interactive mode
        output_dir: output directory (defaults to user-data/outputs)
    """
    if output_dir is None:
        output_dir = OUTPUT_DIR
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / filename
    
    if fig is None:
        fig = plt.gcf()
    
    # Always save the figure
    fig.savefig(output_path, dpi=150, bbox_inches='tight')
    
    if is_interactive:
        print("=" * 60)
        print("Interactive Plot")
        print("=" * 60)
        print("Open this URL in your browser:")
        print("  http://127.0.0.1:8988")
        print("")
        print("Interact with sliders and controls in the browser.")
        print("Press Ctrl+C in terminal to stop the server when done.")
        print("=" * 60)
        plt.show()
    else:
        print(f"Plot saved to {output_path}")


__all__ = ['plt', 'is_interactive', 'show_or_save', 'OUTPUT_DIR']
