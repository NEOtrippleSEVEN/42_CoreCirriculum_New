"""Parses the A-Maze-ing configuration file described in the subject
(chapter IV.3): one 'KEY=VALUE' pair per line, '#' starts a comment line.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal, Optional

Coordinate = tuple[int, int]
Algorithm = Literal["backtracker", "prim"]

_MANDATORY_KEYS = (
    "WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT",
)


class ConfigError(Exception):
    """Raised when the configuration file is missing, malformed, or
    contains values that cannot describe a valid maze."""


@dataclass
class Config:
    """Fully validated maze generation options.

    Ready to be passed straight into
    :class:`mazegen.generator.MazeGenerator`.
    """

    width: int
    height: int
    entry: Coordinate
    exit: Coordinate
    output_file: str
    perfect: bool
    seed: Optional[int] = None
    algorithm: Algorithm = "backtracker"


def parse_config(path: str) -> Config:
    """Read and validate a configuration file.

    Args:
        path: Path to the configuration file to read.

    Returns:
        A fully validated :class:`Config`.

    Raises:
        ConfigError: On a missing file, a syntax error, a missing
            mandatory key, or a value that cannot describe a valid maze.
    """
    raw_values = _read_key_value_pairs(path)

    missing = [key for key in _MANDATORY_KEYS if key not in raw_values]
    if missing:
        raise ConfigError(
            "missing mandatory key(s) in configuration file: "
            + ", ".join(missing)
        )

    width = _parse_positive_int(raw_values["WIDTH"], "WIDTH")
    height = _parse_positive_int(raw_values["HEIGHT"], "HEIGHT")
    entry = _parse_coordinate(raw_values["ENTRY"], "ENTRY")
    exit = _parse_coordinate(raw_values["EXIT"], "EXIT")
    output_file = raw_values["OUTPUT_FILE"].strip()
    if not output_file:
        raise ConfigError("OUTPUT_FILE must not be empty")
    perfect = _parse_bool(raw_values["PERFECT"], "PERFECT")

    seed: Optional[int] = None
    if raw_values.get("SEED"):
        seed = _parse_int(raw_values["SEED"], "SEED")

    raw_algorithm = raw_values.get("ALGORITHM", "backtracker")
    algorithm = raw_algorithm.strip().lower() or "backtracker"
    if algorithm not in ("backtracker", "prim"):
        raise ConfigError(
            f"ALGORITHM must be 'backtracker' or 'prim' "
            f"(got {algorithm!r})"
        )

    _validate_bounds(entry, exit, width, height)

    return Config(
        width=width,
        height=height,
        entry=entry,
        exit=exit,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
        algorithm=algorithm,  # type: ignore[arg-type]
    )


def _read_key_value_pairs(path: str) -> dict[str, str]:
    """Read a KEY=VALUE file into a dict, skipping blank/comment lines."""
    if not os.path.isfile(path):
        raise ConfigError(f"configuration file not found: {path}")

    values: dict[str, str] = {}
    try:
        with open(path, "r", encoding="utf-8") as config_file:
            for line_number, raw_line in enumerate(config_file, start=1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    raise ConfigError(
                        f"{path}:{line_number}: expected KEY=VALUE, "
                        f"got {line!r}"
                    )
                key, _, value = line.partition("=")
                key = key.strip().upper()
                if not key:
                    raise ConfigError(f"{path}:{line_number}: empty key")
                values[key] = value.strip()
    except OSError as exc:
        raise ConfigError(f"could not read {path}: {exc}") from exc
    return values


def _parse_int(value: str, key: str) -> int:
    """Parse value as an int, raising a ConfigError naming key on failure."""
    try:
        return int(value)
    except ValueError:
        raise ConfigError(
            f"{key} must be an integer (got {value!r})"
        ) from None


def _parse_positive_int(value: str, key: str) -> int:
    """Parse value as a strictly positive int."""
    number = _parse_int(value, key)
    if number <= 0:
        raise ConfigError(f"{key} must be a positive integer (got {number})")
    return number


def _parse_coordinate(value: str, key: str) -> Coordinate:
    """Parse a 'x,y' string into an (x, y) tuple of non-negative ints."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key} must be formatted as 'x,y' (got {value!r})")
    try:
        x, y = int(parts[0].strip()), int(parts[1].strip())
    except ValueError:
        raise ConfigError(
            f"{key} must contain two integers (got {value!r})"
        ) from None
    if x < 0 or y < 0:
        raise ConfigError(
            f"{key} coordinates must not be negative (got {value!r})"
        )
    return x, y


def _parse_bool(value: str, key: str) -> bool:
    """Parse a loosely-typed boolean value (True/False/1/0/yes/no)."""
    normalised = value.strip().lower()
    if normalised in ("true", "1", "yes"):
        return True
    if normalised in ("false", "0", "no"):
        return False
    raise ConfigError(f"{key} must be True or False (got {value!r})")


def _validate_bounds(
    entry: Coordinate, exit: Coordinate, width: int, height: int
) -> None:
    """Ensure entry/exit lie inside the grid and are different cells."""
    for name, (x, y) in (("ENTRY", entry), ("EXIT", exit)):
        if not (0 <= x < width and 0 <= y < height):
            raise ConfigError(
                f"{name}={x},{y} is outside the {width}x{height} grid"
            )
    if entry == exit:
        raise ConfigError("ENTRY and EXIT must be different cells")
