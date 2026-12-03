"""Tests for output_writer.py (chapter IV.5 output file format)."""

from __future__ import annotations

from pathlib import Path

from mazegen import MazeGenerator
from output_writer import write_output_file


def test_output_file_format(tmp_path: Path) -> None:
    gen = MazeGenerator(
        width=10, height=8, entry=(0, 0), exit=(9, 7),
        perfect=False, seed=1,
    )
    gen.generate()

    out_path = tmp_path / "maze.txt"
    write_output_file(str(out_path), gen)

    raw = out_path.read_text(encoding="utf-8")
    assert raw.endswith("\n")

    lines = raw.split("\n")
    assert lines[-1] == ""  # trailing newline produces one empty element
    lines = lines[:-1]

    grid_lines = lines[: gen.height]
    assert len(grid_lines) == gen.height
    for line in grid_lines:
        assert len(line) == gen.width
        assert all(ch in "0123456789abcdef" for ch in line)

    assert lines[gen.height] == ""  # the blank separator line
    entry_line = lines[gen.height + 1]
    exit_line = lines[gen.height + 2]
    path_line = lines[gen.height + 3]

    assert entry_line == f"{gen.entry[0]},{gen.entry[1]}"
    assert exit_line == f"{gen.exit[0]},{gen.exit[1]}"
    assert path_line == "".join(gen.solve())
    assert all(ch in "NESW" for ch in path_line)


def test_output_file_cell_values_match_grid(tmp_path: Path) -> None:
    gen = MazeGenerator(
        width=10, height=8, entry=(0, 0), exit=(9, 7),
        perfect=True, seed=2,
    )
    gen.generate()

    out_path = tmp_path / "maze.txt"
    write_output_file(str(out_path), gen)

    lines = out_path.read_text(encoding="utf-8").split("\n")
    for y, line in enumerate(lines[: gen.height]):
        for x, char in enumerate(line):
            assert int(char, 16) == gen.grid[y][x]
