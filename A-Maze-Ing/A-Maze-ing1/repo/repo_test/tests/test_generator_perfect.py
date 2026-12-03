"""Tests for MazeGenerator in PERFECT mode (chapter IV.4)."""

from __future__ import annotations

from typing import Literal

import pytest

from mazegen import MazeGenerator
from tests.conftest import (
    assert_coherent_walls,
    assert_fully_connected,
    assert_no_3x3_open_area,
)

Algorithm = Literal["backtracker", "prim"]


@pytest.mark.parametrize("algorithm", ["backtracker", "prim"])
@pytest.mark.parametrize("seed", [1, 2, 3])
def test_perfect_maze_is_a_spanning_tree(
    algorithm: Algorithm, seed: int
) -> None:
    gen = MazeGenerator(
        width=20, height=15, entry=(0, 0), exit=(19, 14),
        perfect=True, seed=seed, algorithm=algorithm,
    )
    gen.generate()

    assert_coherent_walls(gen)
    assert_fully_connected(gen)
    assert_no_3x3_open_area(gen)

    open_cells = sum(
        1 for y in range(gen.height) for x in range(gen.width)
        if (x, y) not in gen.pattern_cells
    )
    open_edges = _count_open_edges(gen)
    # A perfect maze is a spanning tree: exactly (n - 1) edges for n cells.
    assert open_edges == open_cells - 1


def test_perfect_maze_has_a_unique_path() -> None:
    gen = MazeGenerator(
        width=15, height=11, entry=(0, 0), exit=(14, 10),
        perfect=True, seed=5,
    )
    gen.generate()
    path = gen.solve()
    assert path  # a path must exist
    cells = gen.solve_cells()
    assert cells[0] == gen.entry
    assert cells[-1] == gen.exit
    assert len(cells) == len(set(cells))  # no repeated cell: a simple path


def test_reproducible_with_same_seed() -> None:
    def build() -> MazeGenerator:
        return MazeGenerator(
            width=20, height=15, entry=(0, 0), exit=(19, 14),
            perfect=True, seed=777,
        )

    first = build()
    first.generate()
    second = build()
    second.generate()
    assert first.grid == second.grid
    assert first.solve() == second.solve()


def test_different_seeds_usually_differ() -> None:
    def build(seed: int) -> MazeGenerator:
        return MazeGenerator(
            width=20, height=15, entry=(0, 0), exit=(19, 14),
            perfect=True, seed=seed,
        )

    first = build(1)
    first.generate()
    second = build(2)
    second.generate()
    assert first.grid != second.grid


def _count_open_edges(gen: MazeGenerator) -> int:
    from mazegen import Direction

    count = 0
    for y in range(gen.height):
        for x in range(gen.width):
            if (x, y) in gen.pattern_cells:
                continue
            cell = gen.grid[y][x]
            east_open = not (cell & Direction.EAST)
            south_open = not (cell & Direction.SOUTH)
            east_ok = (x + 1, y) not in gen.pattern_cells
            if x + 1 < gen.width and east_ok and east_open:
                count += 1
            south_ok = (x, y + 1) not in gen.pattern_cells
            if y + 1 < gen.height and south_ok and south_open:
                count += 1
    return count
