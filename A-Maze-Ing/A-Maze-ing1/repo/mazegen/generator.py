"""Core maze generation logic for the A-Maze-ing project.

:class:`MazeGenerator` is the single public entry point of this module.
It builds a rectangular grid maze and stores, for every cell, a 4-bit
mask describing which of its four walls (North, East, South, West) are
closed. This mask uses exactly the bit layout required by the A-Maze-ing
output file format, so it can be written to disk as a single hexadecimal
digit per cell::

    bit 0 (value 1) -> North wall closed
    bit 1 (value 2) -> East  wall closed
    bit 2 (value 4) -> South wall closed
    bit 3 (value 8) -> West  wall closed

Quick start::

    >>> from mazegen import MazeGenerator
    >>> gen = MazeGenerator(width=20, height=15, entry=(0, 0), exit=(19, 14),
    ...                     perfect=False, seed=42)
    >>> gen.generate()
    >>> "".join(gen.solve())  # doctest: +SKIP
    'ESSSEEE...'
"""

from __future__ import annotations

import random
from collections import deque
from enum import IntEnum
from typing import Literal, Optional

from .pattern import pattern_cells_for

Coordinate = tuple[int, int]
Algorithm = Literal["backtracker", "prim"]


class Direction(IntEnum):
    """The four cardinal directions, matching the output file bit layout."""

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8


_ALL_DIRECTIONS: tuple[Direction, ...] = (
    Direction.NORTH,
    Direction.EAST,
    Direction.SOUTH,
    Direction.WEST,
)

_DELTA: dict[Direction, Coordinate] = {
    Direction.NORTH: (0, -1),
    Direction.EAST: (1, 0),
    Direction.SOUTH: (0, 1),
    Direction.WEST: (-1, 0),
}

_OPPOSITE: dict[Direction, Direction] = {
    Direction.NORTH: Direction.SOUTH,
    Direction.SOUTH: Direction.NORTH,
    Direction.EAST: Direction.WEST,
    Direction.WEST: Direction.EAST,
}

_LETTER: dict[Direction, str] = {
    Direction.NORTH: "N",
    Direction.EAST: "E",
    Direction.SOUTH: "S",
    Direction.WEST: "W",
}


class MazeGenerationError(Exception):
    """Raised when a maze cannot be built for the given parameters."""


class MazeGenerator:
    """Builds and stores a random rectangular maze.

    Args:
        width: Number of cells horizontally. Must be at least ``MIN_SIZE``.
        height: Number of cells vertically. Must be at least ``MIN_SIZE``.
        entry: ``(x, y)`` coordinate of the entrance, inside the grid.
        exit: ``(x, y)`` coordinate of the exit, inside the grid, and
            different from ``entry``.
        perfect: If ``True``, generate a perfect maze: exactly one path
            between any two cells, no loops at all. If ``False`` (the
            default), generate a fully connected, loop-rich board with,
            ideally, no dead ends at all, suitable for a Pac-Man-like
            game.
        seed: Optional seed for the random number generator. Reusing the
            same seed (and the same other parameters) always reproduces
            the exact same maze. If omitted, a random seed is generated
            and stored in :attr:`seed` so it can be logged and reused.
        draw_pattern: If ``True`` (the default), reserve a small block of
            cells at the centre of the maze to draw a visible "42" using
            fully closed cells. Automatically skipped - with a message
            appended to :attr:`warnings` - if the maze is too small or if
            the pattern would overlap the entry or the exit.
        algorithm: Either ``"backtracker"`` (recursive backtracker, an
            iterative depth-first search - the default) or ``"prim"``
            (randomized Prim's algorithm). Both produce a valid perfect
            maze as their starting point.

    Attributes:
        grid: ``grid[y][x]`` is the bit mask of closed walls for cell
            ``(x, y)`` (see the module docstring for the bit layout).
        pattern_cells: Set of ``(x, y)`` coordinates that are fully closed
            on purpose to draw the "42" pattern (empty if it was skipped).
        warnings: Human-readable messages describing any requirement that
            had to be relaxed (e.g. the "42" pattern did not fit).
        seed: The actual seed used to generate this maze.

    Raises:
        MazeGenerationError: If any parameter cannot describe a valid
            maze (bad size, out-of-bounds or identical entry/exit, or an
            unknown algorithm name).
    """

    MIN_SIZE = 5
    MAX_SIZE = 300

    def __init__(
        self,
        width: int,
        height: int,
        entry: Coordinate,
        exit: Coordinate,
        perfect: bool = False,
        seed: Optional[int] = None,
        draw_pattern: bool = True,
        algorithm: Algorithm = "backtracker",
    ) -> None:
        self._validate_dimensions(width, height)
        self._validate_coordinate(entry, width, height, "entry")
        self._validate_coordinate(exit, width, height, "exit")
        if entry == exit:
            raise MazeGenerationError("entry and exit must be different cells")
        if algorithm not in ("backtracker", "prim"):
            raise MazeGenerationError(
                f"unknown algorithm {algorithm!r}; "
                "expected 'backtracker' or 'prim'"
            )

        self.width = width
        self.height = height
        self.entry: Coordinate = entry
        self.exit: Coordinate = exit
        self.perfect = perfect
        self.algorithm: Algorithm = algorithm

        self.seed: int = seed if seed is not None else self._random_seed()
        self._rng = random.Random(self.seed)
        self._draw_pattern = draw_pattern

        self.warnings: list[str] = []
        self.pattern_cells: set[Coordinate] = set()
        self.grid: list[list[int]] = self._blank_grid()
        self._generated = False

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def generate(self) -> None:
        """Generate (or regenerate) the maze in place, using the current seed.

        The "42" pattern placement, the spanning tree, and (in Pac-Man
        mode) the braiding/loop steps are all recomputed from scratch, so
        calling this again after :meth:`regenerate` produces a brand new,
        independent maze.
        """
        self.warnings = []
        self.pattern_cells = (
            pattern_cells_for(
                self.width, self.height, self.entry, self.exit, self.warnings
            )
            if self._draw_pattern
            else set()
        )
        self.grid = self._blank_grid()
        self._carve_spanning_tree()
        if not self.perfect:
            self._braid_dead_ends()
            self._ensure_two_routes(self.entry, self.exit)
            self._ensure_open(self._corner_cells() + self._centre_cells())
        self._generated = True

    def regenerate(self, seed: Optional[int] = None) -> None:
        """Pick a new seed (or use the given one) and build a brand new maze.

        Args:
            seed: Optional explicit seed to use. If omitted, a fresh
                random seed is generated.
        """
        self.seed = seed if seed is not None else self._random_seed()
        self._rng = random.Random(self.seed)
        self.generate()

    def solve(self) -> list[str]:
        """Return the shortest path from :attr:`entry` to :attr:`exit`.

        Returns:
            A list of single-character direction letters (``"N"``, ``"E"``,
            ``"S"``, ``"W"``) describing the shortest route.

        Raises:
            MazeGenerationError: If :meth:`generate` has not been called
                yet, or (should never happen for a valid maze) if no path
                exists between entry and exit.
        """
        self._require_generated()
        return self._bfs_path(self.entry, self.exit)

    def solve_cells(self) -> list[Coordinate]:
        """Return the ``(x, y)`` cells visited by the shortest path.

        Returns:
            The list of cells from :attr:`entry` to :attr:`exit`
            (inclusive on both ends).
        """
        self._require_generated()
        cells = [self.entry]
        x, y = self.entry
        for letter in self._bfs_path(self.entry, self.exit):
            direction = next(
                d for d, letter_ in _LETTER.items() if letter_ == letter
            )
            dx, dy = _DELTA[direction]
            x, y = x + dx, y + dy
            cells.append((x, y))
        return cells

    def __repr__(self) -> str:
        """Return a short, unambiguous description useful for debugging."""
        mode = "perfect" if self.perfect else "pacman"
        return (
            f"MazeGenerator(width={self.width}, height={self.height}, "
            f"mode={mode!r}, seed={self.seed})"
        )

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------
    @classmethod
    def _validate_dimensions(cls, width: int, height: int) -> None:
        """Ensure the requested size is within the supported range."""
        if width < cls.MIN_SIZE or height < cls.MIN_SIZE:
            raise MazeGenerationError(
                f"width and height must be at least {cls.MIN_SIZE} "
                f"(got {width}x{height})"
            )
        if width > cls.MAX_SIZE or height > cls.MAX_SIZE:
            raise MazeGenerationError(
                f"width and height must be at most {cls.MAX_SIZE} "
                f"(got {width}x{height})"
            )

    @staticmethod
    def _validate_coordinate(
        point: Coordinate, width: int, height: int, name: str
    ) -> None:
        """Ensure ``point`` lies inside the ``width`` x ``height`` grid."""
        x, y = point
        if not (0 <= x < width and 0 <= y < height):
            raise MazeGenerationError(
                f"{name} {point} is outside the {width}x{height} grid"
            )

    @staticmethod
    def _random_seed() -> int:
        """Return a fresh seed drawn from OS entropy."""
        return random.SystemRandom().randrange(2**31)

    def _require_generated(self) -> None:
        """Raise if :meth:`generate` has not produced a maze yet."""
        if not self._generated:
            raise MazeGenerationError(
                "generate() must be called before solve()"
            )

    # ------------------------------------------------------------------
    # Low level grid helpers
    # ------------------------------------------------------------------
    def _blank_grid(self) -> list[list[int]]:
        """Return a height x width grid with every wall closed."""
        return [
            [0b1111 for _ in range(self.width)] for _ in range(self.height)
        ]

    def _in_bounds(self, x: int, y: int) -> bool:
        """Return True if (x, y) lies inside the grid."""
        return 0 <= x < self.width and 0 <= y < self.height

    def _is_open_cell(self, x: int, y: int) -> bool:
        """Return True if (x, y) is part of the walkable maze (not "42")."""
        return self._in_bounds(x, y) and (x, y) not in self.pattern_cells

    def _degree(self, x: int, y: int) -> int:
        """Return the number of open walls (0-4) around cell (x, y)."""
        return 4 - bin(self.grid[y][x] & 0b1111).count("1")

    def _open_wall(
        self, x: int, y: int, direction: Direction, nx: int, ny: int
    ) -> None:
        """Open the wall between (x, y) and its neighbour (nx, ny)."""
        self.grid[y][x] &= ~direction & 0b1111
        self.grid[ny][nx] &= ~_OPPOSITE[direction] & 0b1111

    def _neighbours(
        self, x: int, y: int
    ) -> list[tuple[Direction, Coordinate]]:
        """Return the walkable geometric neighbours of (x, y), regardless
        of whether a wall currently separates them."""
        result: list[tuple[Direction, Coordinate]] = []
        for direction in _ALL_DIRECTIONS:
            dx, dy = _DELTA[direction]
            nx, ny = x + dx, y + dy
            if self._is_open_cell(nx, ny):
                result.append((direction, (nx, ny)))
        return result

    def _corner_cells(self) -> list[Coordinate]:
        """Return the four corner coordinates of the grid."""
        return [
            (0, 0),
            (self.width - 1, 0),
            (0, self.height - 1),
            (self.width - 1, self.height - 1),
        ]

    def _centre_cells(self) -> list[Coordinate]:
        """Return the single, integer-rounded centre coordinate of the grid."""
        return [(self.width // 2, self.height // 2)]

    # ------------------------------------------------------------------
    # "No large open area" rule (no fully open 3x3 block of cells)
    # ------------------------------------------------------------------
    def _creates_large_open_area(
        self, x: int, y: int, direction: Direction, nx: int, ny: int
    ) -> bool:
        """Return True if opening this wall would create a fully open 3x3
        block of cells, which the subject forbids."""
        original_a = self.grid[y][x]
        original_b = self.grid[ny][nx]
        self._open_wall(x, y, direction, nx, ny)
        try:
            return any(
                self._is_block_fully_open(top_left)
                for top_left in self._windows_covering(x, y, nx, ny)
            )
        finally:
            self.grid[y][x] = original_a
            self.grid[ny][nx] = original_b

    def _windows_covering(
        self, x1: int, y1: int, x2: int, y2: int
    ) -> list[Coordinate]:
        """Return the top-left corners of every 3x3 window that contains
        both (x1, y1) and (x2, y2)."""
        min_x, max_x = min(x1, x2), max(x1, x2)
        min_y, max_y = min(y1, y2), max(y1, y2)
        windows = []
        for wx in range(max_x - 2, min_x + 1):
            for wy in range(max_y - 2, min_y + 1):
                if 0 <= wx <= self.width - 3 and 0 <= wy <= self.height - 3:
                    windows.append((wx, wy))
        return windows

    def _is_block_fully_open(self, top_left: Coordinate) -> bool:
        """Return True if the 3x3 block starting at top_left has no
        internal walls at all (and contains no "42" pattern cell)."""
        wx, wy = top_left
        cells = [(wx + i, wy + j) for j in range(3) for i in range(3)]
        if any(cell in self.pattern_cells for cell in cells):
            return False
        for j in range(3):
            for i in range(2):
                if self.grid[wy + j][wx + i] & Direction.EAST:
                    return False
        for j in range(2):
            for i in range(3):
                if self.grid[wy + j][wx + i] & Direction.SOUTH:
                    return False
        return True

    # ------------------------------------------------------------------
    # Spanning tree construction (perfect maze base)
    # ------------------------------------------------------------------
    def _carve_spanning_tree(self) -> None:
        """Carve a perfect maze (spanning tree) over every non-pattern cell."""
        if self.algorithm == "prim":
            self._carve_prim()
        else:
            self._carve_backtracker()
        self._connect_remaining_components()

    def _carve_backtracker(self) -> None:
        """Carve a spanning tree using an iterative recursive backtracker."""
        visited: set[Coordinate] = {self.entry}
        stack: list[Coordinate] = [self.entry]
        while stack:
            x, y = stack[-1]
            candidates = [
                (direction, pos)
                for direction, pos in self._neighbours(x, y)
                if pos not in visited
            ]
            if not candidates:
                stack.pop()
                continue
            direction, (nx, ny) = self._rng.choice(candidates)
            self._open_wall(x, y, direction, nx, ny)
            visited.add((nx, ny))
            stack.append((nx, ny))

    def _carve_prim(self) -> None:
        """Carve a spanning tree using randomized Prim's algorithm."""
        visited: set[Coordinate] = {self.entry}
        frontier: list[tuple[Coordinate, Direction, Coordinate]] = [
            (self.entry, direction, pos)
            for direction, pos in self._neighbours(*self.entry)
        ]
        while frontier:
            index = self._rng.randrange(len(frontier))
            (x, y), direction, (nx, ny) = frontier.pop(index)
            if (nx, ny) in visited:
                continue
            self._open_wall(x, y, direction, nx, ny)
            visited.add((nx, ny))
            for direction2, pos2 in self._neighbours(nx, ny):
                if pos2 not in visited:
                    frontier.append(((nx, ny), direction2, pos2))

    def _connect_remaining_components(self) -> None:
        """Defensive step: if the "42" pattern happens to split the maze
        into several disconnected regions, stitch them back together so
        the whole maze stays fully connected, as required."""
        all_cells = {
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in self.pattern_cells
        }
        visited = self._reachable_from(self.entry)
        remaining = all_cells - visited
        while remaining:
            component = self._reachable_from(next(iter(remaining)))
            self._stitch(visited, component)
            visited |= component
            remaining -= component

    def _reachable_from(self, start: Coordinate) -> set[Coordinate]:
        """Return every cell reachable from start through open walls."""
        seen = {start}
        stack = [start]
        while stack:
            x, y = stack.pop()
            for direction in _ALL_DIRECTIONS:
                if self.grid[y][x] & direction:
                    continue
                dx, dy = _DELTA[direction]
                pos = (x + dx, y + dy)
                if pos not in seen and self._is_open_cell(*pos):
                    seen.add(pos)
                    stack.append(pos)
        return seen

    def _stitch(
        self, visited: set[Coordinate], component: set[Coordinate]
    ) -> None:
        """Open exactly one wall between an already-visited region and a
        still-disconnected component."""
        for (x, y) in component:
            for direction, (nx, ny) in self._neighbours(x, y):
                if (nx, ny) in visited:
                    self._open_wall(x, y, direction, nx, ny)
                    return
        raise MazeGenerationError(  # pragma: no cover - unreachable
            "internal error: could not connect all regions of the maze"
        )

    # ------------------------------------------------------------------
    # "Pac-Man" mode: braiding (dead-end removal) and redundant routes
    # ------------------------------------------------------------------
    def _braid_dead_ends(self) -> None:
        """Open one extra wall per dead-end cell whenever possible, so the
        board has as few dead ends as possible - ideally none at all."""
        made_progress = True
        while made_progress:
            made_progress = False
            dead_ends = [
                (x, y)
                for y in range(self.height)
                for x in range(self.width)
                if (x, y) not in self.pattern_cells and self._degree(x, y) == 1
            ]
            self._rng.shuffle(dead_ends)
            for (x, y) in dead_ends:
                if self._degree(x, y) != 1:
                    continue  # already fixed as a side effect this pass
                if self._open_one_more_wall(x, y):
                    made_progress = True

    def _open_one_more_wall(self, x: int, y: int) -> bool:
        """Try to open one closed wall of (x, y), without creating a
        larger-than-2-cell-wide open area.

        Returns:
            True if a wall was opened, False if no valid candidate exists.
        """
        candidates = [
            (direction, pos)
            for direction, pos in self._neighbours(x, y)
            if self.grid[y][x] & direction
        ]
        self._rng.shuffle(candidates)
        for direction, (nx, ny) in candidates:
            if self._creates_large_open_area(x, y, direction, nx, ny):
                continue
            self._open_wall(x, y, direction, nx, ny)
            return True
        return False

    def _ensure_two_routes(self, a: Coordinate, b: Coordinate) -> None:
        """Guarantee at least two edge-independent routes between a and b.

        Even after :meth:`_braid_dead_ends` removes every dead end, a
        maze can still have a "bottleneck corridor" of degree-2 cells
        acting as a single point of failure between two well-connected
        regions (imagine two open rooms joined by one narrow, single-file
        passage). Each pass below finds *one* such bottleneck - via a
        max-flow computation capped at 2 units - and opens exactly one
        closed wall that crosses it, which is guaranteed (by the
        max-flow/min-cut theorem) to remove that specific bottleneck.
        Repeating this handles the rare case of several bottlenecks in a
        row.
        """
        max_attempts = 64  # generous: real mazes need only a handful
        for _ in range(max_attempts):
            capacity = self._build_capacity_graph()
            flow, reachable = self._max_flow(a, b, capacity, cap=2)
            if flow >= 2:
                return
            if not self._open_edge_crossing_cut(reachable):
                break
        self.warnings.append(
            "could not guarantee two independent entry/exit routes without "
            "breaking another maze rule on this particular layout"
        )

    def _open_edge_crossing_cut(self, reachable: set[Coordinate]) -> bool:
        """Open one closed wall that leads out of reachable, chosen so it
        does not create an overly large open area.

        Returns:
            True if a wall was opened, False if no valid candidate exists.
        """
        candidates = [
            (x, y, direction, nx, ny)
            for (x, y) in reachable
            for direction, (nx, ny) in self._neighbours(x, y)
            if (nx, ny) not in reachable and (self.grid[y][x] & direction)
        ]
        self._rng.shuffle(candidates)
        for (x, y, direction, nx, ny) in candidates:
            if self._creates_large_open_area(x, y, direction, nx, ny):
                continue
            self._open_wall(x, y, direction, nx, ny)
            return True
        return False

    def _ensure_open(self, cells: list[Coordinate]) -> None:
        """Make sure every cell in cells has at least two open walls.

        Opening a single wall is not always enough (a cell could still be
        fully closed at this point), so keep opening walls until the cell
        is a real corridor or no further wall can legally be opened.
        """
        for (x, y) in cells:
            if (x, y) in self.pattern_cells:
                continue
            while self._degree(x, y) < 2:
                if not self._open_one_more_wall(x, y):
                    break

    def _build_capacity_graph(
        self,
    ) -> dict[tuple[Coordinate, Coordinate], int]:
        """Return a unit-capacity directed residual graph over every
        currently open wall (both directions, since walls are two-way)."""
        capacity: dict[tuple[Coordinate, Coordinate], int] = {}
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.pattern_cells:
                    continue
                for direction, (nx, ny) in self._neighbours(x, y):
                    if not (self.grid[y][x] & direction):
                        capacity[((x, y), (nx, ny))] = 1
        return capacity

    def _edge_disjoint_paths(
        self, source: Coordinate, target: Coordinate, cap: int = 2
    ) -> int:
        """Return min(number of edge-disjoint paths, cap) between source
        and target (Menger's theorem via a small unit-capacity max-flow).
        Mainly useful for tests/diagnostics; :meth:`_ensure_two_routes`
        uses :meth:`_max_flow` directly to also get the min-cut side."""
        capacity = self._build_capacity_graph()
        flow, _ = self._max_flow(source, target, capacity, cap=cap)
        return flow

    def _max_flow(
        self,
        source: Coordinate,
        target: Coordinate,
        capacity: dict[tuple[Coordinate, Coordinate], int],
        cap: int,
    ) -> tuple[int, set[Coordinate]]:
        """Run Edmonds-Karp (repeated BFS augmenting paths) up to cap
        units of unit-capacity flow.

        Returns:
            A tuple ``(flow, reachable)``. ``flow`` is the number of
            edge-disjoint paths found (at most ``cap``). If ``flow`` is
            below ``cap``, ``reachable`` is the set of nodes reachable
            from ``source`` in the final residual graph - i.e. the
            source-side of a minimum a/b cut, by the max-flow/min-cut
            theorem; otherwise it is just ``{source}`` (unused).
        """
        flow = 0
        while flow < cap:
            parent = self._bfs_augmenting_path(source, target, capacity)
            if parent is None:
                break
            node = target
            while node != source:
                previous = parent[node]
                forward = (previous, node)
                backward = (node, previous)
                capacity[forward] = capacity.get(forward, 0) - 1
                capacity[backward] = capacity.get(backward, 0) + 1
                node = previous
            flow += 1
        if flow >= cap:
            return flow, {source}
        return flow, self._residual_reachable(source, capacity)

    @staticmethod
    def _residual_reachable(
        source: Coordinate, capacity: dict[tuple[Coordinate, Coordinate], int]
    ) -> set[Coordinate]:
        """Return every node reachable from source via positive-capacity
        residual edges."""
        adjacency: dict[Coordinate, list[Coordinate]] = {}
        for (u, v) in capacity:
            adjacency.setdefault(u, []).append(v)
        seen = {source}
        stack = [source]
        while stack:
            node = stack.pop()
            for neighbour in adjacency.get(node, []):
                edge = (node, neighbour)
                if neighbour not in seen and capacity.get(edge, 0) > 0:
                    seen.add(neighbour)
                    stack.append(neighbour)
        return seen

    @staticmethod
    def _bfs_augmenting_path(
        source: Coordinate,
        target: Coordinate,
        capacity: dict[tuple[Coordinate, Coordinate], int],
    ) -> Optional[dict[Coordinate, Coordinate]]:
        """Find one augmenting path from source to target in the residual
        graph described by capacity, or None if none exists."""
        adjacency: dict[Coordinate, list[Coordinate]] = {}
        for (u, v) in capacity:
            adjacency.setdefault(u, []).append(v)

        parent: dict[Coordinate, Coordinate] = {}
        visited = {source}
        queue: deque[Coordinate] = deque([source])
        while queue:
            node = queue.popleft()
            if node == target:
                return parent
            for neighbour in adjacency.get(node, []):
                edge = (node, neighbour)
                if neighbour in visited or capacity.get(edge, 0) <= 0:
                    continue
                visited.add(neighbour)
                parent[neighbour] = node
                queue.append(neighbour)
        return None

    # ------------------------------------------------------------------
    # Shortest path (BFS)
    # ------------------------------------------------------------------
    def _bfs_path(self, start: Coordinate, goal: Coordinate) -> list[str]:
        """Return the shortest start -> goal path as a list of letters."""
        if start == goal:
            return []
        parent: dict[Coordinate, tuple[Coordinate, Direction]] = {}
        visited = {start}
        queue: deque[Coordinate] = deque([start])
        while queue:
            x, y = queue.popleft()
            if (x, y) == goal:
                break
            for direction, (nx, ny) in self._neighbours(x, y):
                if self.grid[y][x] & direction:
                    continue  # wall present, can't pass through
                if (nx, ny) in visited:
                    continue
                visited.add((nx, ny))
                parent[(nx, ny)] = ((x, y), direction)
                queue.append((nx, ny))
        if goal not in visited:
            raise MazeGenerationError(  # pragma: no cover
                "no path found between entry and exit"
            )
        letters: list[str] = []
        node = goal
        while node != start:
            previous, direction = parent[node]
            letters.append(_LETTER[direction])
            node = previous
        letters.reverse()
        return letters
