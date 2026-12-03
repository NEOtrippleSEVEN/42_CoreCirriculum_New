#!/usr/bin/env python3
"""Loading Programs: pandas/numpy/matplotlib pipeline demo.

Demonstrates checking dependencies gracefully and contrasts pip
(``requirements.txt``) with Poetry (``pyproject.toml``) dependency
management.
"""
import sys
from importlib import metadata
from importlib.util import find_spec
from typing import Optional

REQUIRED_PACKAGES = ["pandas", "numpy", "matplotlib"]
OPTIONAL_PACKAGES = ["requests"]

DESCRIPTIONS = {
    "pandas": "Data manipulation ready",
    "numpy": "Numerical computation ready",
    "matplotlib": "Visualization ready",
    "requests": "Network access ready",
}


def package_version(name: str) -> Optional[str]:
    """Return the installed version of ``name``, or None if missing."""
    if find_spec(name) is None:
        return None
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return "unknown"


def check_dependencies() -> dict[str, Optional[str]]:
    """Check availability/version of every package this program uses."""
    packages = REQUIRED_PACKAGES + OPTIONAL_PACKAGES
    return {name: package_version(name) for name in packages}


def print_dependency_report(statuses: dict[str, Optional[str]]) -> None:
    """Print an [OK]/[MISSING] line per package, with its version."""
    print("Checking dependencies:")
    for name, version in statuses.items():
        description = DESCRIPTIONS.get(name, "ready")
        if version is None:
            print(f"[MISSING] {name} - not installed")
        else:
            print(f"[OK] {name} ({version}) - {description}")
    print()


def missing_required(statuses: dict[str, Optional[str]]) -> list[str]:
    """Return the names of required packages that are not installed."""
    return [name for name in REQUIRED_PACKAGES if statuses[name] is None]


def print_install_instructions(missing: list[str]) -> None:
    """Explain, gracefully, how to install what is missing."""
    print(f"Missing required dependencies: {', '.join(missing)}")
    print()
    print("Install with pip:")
    print("  pip install -r requirements.txt")
    print("  python3 loading.py")
    print()
    print("Install with Poetry:")
    print("  poetry install")
    print("  poetry run python loading.py")


def compare_pip_and_poetry() -> None:
    """Contrast pip + requirements.txt with Poetry + pyproject.toml."""
    print("pip vs Poetry:")
    print("  pip installs exactly what requirements.txt lists and does")
    print("  not lock transitive dependencies, so two installs done")
    print("  days apart can silently resolve to different versions.")
    print("  Poetry resolves the whole dependency graph once and writes")
    print("  poetry.lock, so 'poetry install' reproduces the exact same")
    print("  versions on every machine, every time.")
    print()


def simulate_matrix_data(rows: int) -> "dict[str, object]":
    """Generate simulated Matrix telemetry using numpy (the data source).

    numpy.random is the actual source of every value here -- nothing is
    hardcoded, and no plain list()/range() stands in for real data.
    """
    import numpy as np

    rng = np.random.default_rng(seed=42)
    return {
        "signal": rng.normal(loc=0.0, scale=1.0, size=rows),
        "load_percent": rng.uniform(low=0.0, high=100.0, size=rows),
    }


def analyze_matrix_data(rows: int = 1000) -> str:
    """Build a DataFrame from simulated data and plot it. Return the path."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd

    print("Analyzing Matrix data...")
    print(f"Processing {rows} data points...")
    frame = pd.DataFrame(simulate_matrix_data(rows))

    print("Generating visualization...")
    figure, axis = plt.subplots()
    axis.hist(frame["signal"], bins=30)
    axis.set_title("Matrix Signal Distribution")
    axis.set_xlabel("signal")
    axis.set_ylabel("count")

    output_path = "matrix_analysis.png"
    figure.savefig(output_path)
    plt.close(figure)
    return output_path


def main() -> None:
    print("LOADING STATUS: Loading programs...")
    print()

    statuses = check_dependencies()
    print_dependency_report(statuses)

    missing = missing_required(statuses)
    if missing:
        print_install_instructions(missing)
        sys.exit(1)

    compare_pip_and_poetry()
    output_path = analyze_matrix_data()

    print("Analysis complete!")
    print(f"Results saved to: {output_path}")


if __name__ == "__main__":
    main()
