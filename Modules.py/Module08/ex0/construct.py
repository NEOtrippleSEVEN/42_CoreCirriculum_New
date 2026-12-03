#!/usr/bin/env python3
"""The Construct: detects and reports on the active Python environment."""
import os
import site
import sys


def in_virtual_env() -> bool:
    """Return True if the interpreter is running inside a virtual env."""
    return sys.prefix != sys.base_prefix


def env_name() -> str:
    """Return a human-friendly name for the active virtual environment."""
    virtual_env = os.environ.get("VIRTUAL_ENV")
    if virtual_env:
        return os.path.basename(virtual_env.rstrip(os.sep))
    return os.path.basename(sys.prefix)


def site_packages_paths() -> list[str]:
    """Return the directories where packages get installed."""
    try:
        return site.getsitepackages()
    except AttributeError:
        if os.name == "nt":
            return [os.path.join(sys.prefix, "Lib", "site-packages")]
        version = f"python{sys.version_info.major}.{sys.version_info.minor}"
        return [os.path.join(sys.prefix, "lib", version, "site-packages")]


def print_outside_matrix() -> None:
    """Report that we're stuck in the global environment."""
    print("MATRIX STATUS: You're still plugged in")
    print()
    print(f"Current Python: {sys.executable}")
    print("Virtual Environment: None detected")
    print()
    print("WARNING: You're in the global environment!")
    print("The machines can see everything you install.")
    print()
    print("To enter the construct, run:")
    print("python -m venv matrix_env")
    print("source matrix_env/bin/activate # On Unix")
    print("matrix_env\\Scripts\\activate  # On Windows")
    print()
    print("Then run this program again.")


def print_inside_construct() -> None:
    """Report the details of the isolated environment we're inside."""
    print("MATRIX STATUS: Welcome to the construct")
    print()
    print(f"Current Python: {sys.executable}")
    print(f"Virtual Environment: {env_name()}")
    print(f"Environment Path: {sys.prefix}")
    print()
    print("SUCCESS: You're in an isolated environment!")
    print("Safe to install packages without affecting")
    print("the global system.")
    print()
    print("Package installation path:")
    for path in site_packages_paths():
        print(path)


def main() -> None:
    if in_virtual_env():
        print_inside_construct()
    else:
        print_outside_matrix()


if __name__ == "__main__":
    main()
