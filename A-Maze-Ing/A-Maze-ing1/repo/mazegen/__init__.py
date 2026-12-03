"""mazegen - a reusable, seed-reproducible 2D grid maze generator.

This package exposes a single public class, :class:`MazeGenerator`, able
to build either:

- a **perfect** maze: a spanning tree, i.e. exactly one path between any
  two cells (no loops at all), or
- a **Pac-Man-style** board: fully connected, at least two independent
  routes between the entry and the exit, no large (3x3+) open areas, and
  (by default) as close to zero dead ends as geometrically possible.

See ``mazegen/README.md`` (bundled with this package) for a quick-start
guide, or read the docstring of :class:`mazegen.generator.MazeGenerator`.
"""

from __future__ import annotations

from .generator import Direction, MazeGenerationError, MazeGenerator

__all__ = ["MazeGenerator", "MazeGenerationError", "Direction"]
__version__ = "1.0.0"
