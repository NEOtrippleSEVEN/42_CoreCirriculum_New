"""Writes the maze to disk using the exact output format required by the
A-Maze-ing subject (chapter IV.5): one hexadecimal digit per cell (rows on
separate lines), then a blank line, then the entry coordinates, the exit
coordinates, and the shortest path - one per line - every line ending
with '\n'.
"""

from __future__ import annotations

from mazegen import MazeGenerator


def write_output_file(path: str, generator: MazeGenerator) -> None:
    """Write generator's maze to path, following the subject's format.

    Args:
        path: Destination file path.
        generator: An already-:meth:`~mazegen.MazeGenerator.generate`-d
            maze.

    Raises:
        OSError: If the file cannot be written (disk full, no
            permission, invalid path, ...). Left to the caller to catch
            and report, so this module stays purely about formatting.
    """
    lines: list[str] = [
        "".join(format(cell, "x") for cell in row)
        for row in generator.grid
    ]
    lines.append("")  # blank separator line, as required
    lines.append(f"{generator.entry[0]},{generator.entry[1]}")
    lines.append(f"{generator.exit[0]},{generator.exit[1]}")
    lines.append("".join(generator.solve()))

    content = "\n".join(lines) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as output_file:
        output_file.write(content)
