"""Tests for config_parser.py."""

from __future__ import annotations

from pathlib import Path

import pytest

from config_parser import ConfigError, parse_config


def write_config(tmp_path: Path, text: str) -> str:
    """Write text to a temporary config file and return its path."""
    path = tmp_path / "config.txt"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_parses_valid_config(tmp_path: Path) -> None:
    path = write_config(
        tmp_path,
        """
        # a comment, should be ignored
        WIDTH=20
        HEIGHT=15
        ENTRY=0,0
        EXIT=19,14
        OUTPUT_FILE=maze.txt
        PERFECT=False
        SEED=42
        ALGORITHM=prim
        """.replace("        ", ""),
    )
    config = parse_config(path)
    assert config.width == 20
    assert config.height == 15
    assert config.entry == (0, 0)
    assert config.exit == (19, 14)
    assert config.output_file == "maze.txt"
    assert config.perfect is False
    assert config.seed == 42
    assert config.algorithm == "prim"


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        parse_config(str(tmp_path / "does_not_exist.txt"))


def test_missing_mandatory_key_raises(tmp_path: Path) -> None:
    path = write_config(tmp_path, "WIDTH=20\nHEIGHT=15\n")
    with pytest.raises(ConfigError, match="missing mandatory"):
        parse_config(path)


def test_bad_syntax_raises(tmp_path: Path) -> None:
    path = write_config(tmp_path, "WIDTH 20\n")
    with pytest.raises(ConfigError, match="KEY=VALUE"):
        parse_config(path)


@pytest.mark.parametrize(
    "bad_value",
    ["abc", "1.5", ""],
)
def test_non_integer_width_raises(tmp_path: Path, bad_value: str) -> None:
    path = write_config(
        tmp_path,
        f"WIDTH={bad_value}\nHEIGHT=15\nENTRY=0,0\nEXIT=1,1\n"
        "OUTPUT_FILE=maze.txt\nPERFECT=True\n",
    )
    with pytest.raises(ConfigError):
        parse_config(path)


def test_entry_out_of_bounds_raises(tmp_path: Path) -> None:
    path = write_config(
        tmp_path,
        "WIDTH=10\nHEIGHT=10\nENTRY=50,50\nEXIT=1,1\n"
        "OUTPUT_FILE=maze.txt\nPERFECT=True\n",
    )
    with pytest.raises(ConfigError, match="outside"):
        parse_config(path)


def test_same_entry_and_exit_raises(tmp_path: Path) -> None:
    path = write_config(
        tmp_path,
        "WIDTH=10\nHEIGHT=10\nENTRY=1,1\nEXIT=1,1\n"
        "OUTPUT_FILE=maze.txt\nPERFECT=True\n",
    )
    with pytest.raises(ConfigError, match="different"):
        parse_config(path)


def test_unknown_algorithm_raises(tmp_path: Path) -> None:
    path = write_config(
        tmp_path,
        "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=1,1\n"
        "OUTPUT_FILE=maze.txt\nPERFECT=True\nALGORITHM=dijkstra\n",
    )
    with pytest.raises(ConfigError, match="ALGORITHM"):
        parse_config(path)


def test_bad_perfect_value_raises(tmp_path: Path) -> None:
    path = write_config(
        tmp_path,
        "WIDTH=10\nHEIGHT=10\nENTRY=0,0\nEXIT=1,1\n"
        "OUTPUT_FILE=maze.txt\nPERFECT=maybe\n",
    )
    with pytest.raises(ConfigError, match="PERFECT"):
        parse_config(path)
