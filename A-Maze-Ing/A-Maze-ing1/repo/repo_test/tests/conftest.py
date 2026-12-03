"""Shared helpers for the test suite: generic maze invariant checks that
mirror the rules described in chapter IV.4 of the subject."""

from __future__ import annotations

from mazegen import Direction, MazeGenerator

_DELTA: dict[Direction, tuple[int, int]] = {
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


def degree(gen: MazeGenerator, x: int, y: int) -> int:
    """Return the number of open walls (0-4) around cell (x, y)."""
    return 4 - bin(gen.grid[y][x] & 0b1111).count("1")


def assert_coherent_walls(gen: MazeGenerator) -> None:
    """Every shared wall must be encoded identically by both neighbours,
    and every border-facing wall must be closed."""
    for y in range(gen.height):
        for x in range(gen.width):
            cell = gen.grid[y][x]
            for direction in Direction:
                dx, dy = _DELTA[direction]
                nx, ny = x + dx, y + dy
                if not (0 <= nx < gen.width and 0 <= ny < gen.height):
                    assert cell & direction, (
                        f"border cell ({x},{y}) is open to the "
                        f"outside via {direction.name}"
                    )
                    continue
                neighbour_cell = gen.grid[ny][nx]
                mine_closed = bool(cell & direction)
                theirs_closed = bool(neighbour_cell & _OPPOSITE[direction])
                assert mine_closed == theirs_closed, (
                    f"incoherent wall between ({x},{y}) and "
                    f"({nx},{ny}) ({direction.name})"
                )


def assert_fully_connected(gen: MazeGenerator) -> None:
    """Every non-'42' cell must be reachable from every other one."""
    all_cells = {
        (x, y)
        for y in range(gen.height)
        for x in range(gen.width)
        if (x, y) not in gen.pattern_cells
    }
    start = next(iter(all_cells))
    seen = {start}
    stack = [start]
    while stack:
        x, y = stack.pop()
        cell = gen.grid[y][x]
        for direction in Direction:
            if cell & direction:
                continue
            dx, dy = _DELTA[direction]
            pos = (x + dx, y + dy)
            if pos in all_cells and pos not in seen:
                seen.add(pos)
                stack.append(pos)
    missing = all_cells - seen
    assert not missing, (
        f"{len(missing)} cell(s) not connected to the rest of the maze"
    )


def assert_no_3x3_open_area(gen: MazeGenerator) -> None:
    """No 3x3 block of cells may be fully open (no internal walls at all)."""
    for wy in range(gen.height - 2):
        for wx in range(gen.width - 2):
            cells = [(wx + i, wy + j) for j in range(3) for i in range(3)]
            if any(c in gen.pattern_cells for c in cells):
                continue
            fully_open = all(
                not (gen.grid[wy + j][wx + i] & Direction.EAST)
                for j in range(3)
                for i in range(2)
            ) and all(
                not (gen.grid[wy + j][wx + i] & Direction.SOUTH)
                for j in range(2)
                for i in range(3)
            )
            assert not fully_open, f"3x3 fully open block found at {(wx, wy)}"


def count_dead_ends(gen: MazeGenerator) -> int:
    """Count cells (excluding the '42' pattern) with exactly one open wall."""
    return sum(
        1
        for y in range(gen.height)
        for x in range(gen.width)
        if (x, y) not in gen.pattern_cells and degree(gen, x, y) == 1
    )
