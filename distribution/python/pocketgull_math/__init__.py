"""
PocketGull Math & Algo: 1-Line Matplotlib & Scientific Visualization Integration
===============================================================================
Registers PocketGull Math, Algo, Genome, Chem, and Mono fonts and configures
publication-grade clinical, algorithmic complexity, and telemetry stylesheets.
"""

import os

try:
    import matplotlib.pyplot as plt
    import matplotlib.font_manager as fm
except ImportError:
    plt = None
    fm = None

__version__ = "4.0.1"

_PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_FONTS_DIR = os.path.abspath(os.path.join(_PACKAGE_DIR, "..", "..", "..", "fonts", "ttf"))
_REPO_STYLES_DIR = os.path.abspath(os.path.join(_PACKAGE_DIR, "..", "..", "matplotlib"))


def get_font_path(font_name="PocketGull-Math.ttf"):
    """Returns absolute path to specified PocketGull font."""
    bundled = os.path.join(_PACKAGE_DIR, "fonts", font_name)
    if os.path.isfile(bundled):
        return bundled
    repo_font = os.path.join(_REPO_FONTS_DIR, font_name)
    if os.path.isfile(repo_font):
        return repo_font
    for sys_dir in (
        os.path.expanduser("~/Library/Fonts"),
        os.path.expanduser("~/.local/share/fonts/pocketgull"),
        os.path.expanduser("~/.local/share/fonts"),
        "/usr/local/share/fonts/pocketgull",
        os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),
    ):
        candidate = os.path.join(sys_dir, font_name)
        if sys_dir and os.path.isfile(candidate):
            return candidate
    return None


def register_font(font_name="PocketGull-Math.ttf"):
    """Registers font into matplotlib's font manager."""
    if fm is None:
        return False
    path = get_font_path(font_name)
    if path and os.path.isfile(path):
        fm.fontManager.addfont(path)
        return True
    return False


def use(theme="dark", vector_paths=True):
    """
    1-Line Setup: Registers PocketGull Math/Algo fonts and applies the specified style.

    Parameters:
    - theme: 'dark' (clinical obsidian HUD), 'light' (medical paper/journal),
             'algo', 'cs', or 'benchmark' (600 UPM zero-kern CS complexity & benchmarks),
             'astro' or 'astro-night' (observatory scotopic red night vision),
             'bio' or 'genomics' (bioinformatics & single-cell RNA-seq),
             'soft' or 'math-soft' (felt-marker softened humanist mathematics),
             'chem-soft' or 'chem' (soft organic chemistry & pharmacology).
    - vector_paths: If True, sets svg.fonttype='path' to guarantee 100% visual
                    parity on viewers without the font installed.
    """
    if plt is None:
        raise RuntimeError("matplotlib is required for pocketgull_math.use()")
    for cut in (
        "PocketGull-Math.ttf",
        "PocketGullMono-Regular.ttf",
        "PocketGull-Chem.ttf",
        "PocketGull-Algo.ttf",
        "PocketGull-Algo-Bold.ttf",
        "PocketGull-Algo-Italic.ttf",
        "PocketGull-Genome.ttf",
    ):
        register_font(cut)

    alias_map = {
        "astro": "astro-night",
        "night": "astro-night",
        "genomics": "bio",
        "soft": "math-soft",
        "chem": "chem-soft",
        "cs": "algo",
        "benchmark": "algo",
        "complexity": "algo",
    }
    canonical_theme = alias_map.get(theme, theme)
    style_name = f"pocketgull-{canonical_theme}.mplstyle"
    style_path = os.path.join(_PACKAGE_DIR, "styles", style_name)
    if not os.path.isfile(style_path):
        style_path = os.path.join(_REPO_STYLES_DIR, style_name)

    if os.path.isfile(style_path):
        plt.style.use(style_path)
    else:
        base_family = "PocketGull Algo" if canonical_theme == "algo" else "PocketGull Math"
        plt.rcParams["font.family"] = base_family
        plt.rcParams["mathtext.fontset"] = "custom"
        plt.rcParams["mathtext.rm"] = "PocketGull Math"
        plt.rcParams["mathtext.it"] = "PocketGull Math:italic"
        plt.rcParams["mathtext.bf"] = "PocketGull Math:bold"
        if canonical_theme in ("dark", "algo"):
            plt.rcParams["figure.facecolor"] = "#09090b"
            plt.rcParams["axes.facecolor"] = "#121217"
            plt.rcParams["text.color"] = "#f4f4f5"
            plt.rcParams["axes.labelcolor"] = "#a1a1aa"
            plt.rcParams["xtick.color"] = "#a1a1aa"
            plt.rcParams["ytick.color"] = "#a1a1aa"

    if vector_paths:
        plt.rcParams["svg.fonttype"] = "path"

    plt.rcParams["pdf.fonttype"] = 42
    plt.rcParams["ps.fonttype"] = 42


def use_algo(vector_paths=True):
    """1-Line CS Complexity & Systems Benchmark Matplotlib Setup (PocketGull Algo + Math)."""
    return use("algo", vector_paths=vector_paths)


# Convenience aliases
use_math = use
setup_matplotlib = use
