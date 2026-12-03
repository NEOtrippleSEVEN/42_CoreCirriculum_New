"""Tests for MazeGenerator in Pac-Man mode (PERFECT=False, chapter IV.4).

This is the mode carrying every hard invariant of the subject - full
connectivity, no large open area, no dead ends, two independent
entry/exit routes, open corners and centre - so it gets the most
coverage.
"""

from __future__ import annotations

from typing import Literal

import pytest

from mazegen import MazeGenerationError, MazeGenerator
from tests.conftest import (
    assert_coherent_walls,
    assert_fully_connected,
    assert_no_3x3_open_area,
    count_dead_ends,
    degree,
)

Algorithm = Literal["backtracker", "prim"]

_ALGORITHMS: list[Algorithm] = ["backtracker", "prim"]


def build(
    width: int = 20,
    height: int = 15,
    seed: int = 1,
    algorithm: Algorithm = "backtracker",
) -> MazeGenerator:
    """Build and generate a Pac-Man board with sensible defaults."""
    generator = MazeGenerator(
        width=width,
        height=height,
        entry=(0, 0),
        exit=(width - 1, height - 1),
        perfect=False,
        seed=seed,
        algorithm=algorithm,
    )
    generator.generate()
    return generator


@pytest.mark.parametrize("algorithm", _ALGORITHMS)
@pytest.mark.parametrize("seed", [1, 2, 3, 4])
def test_board_satisfies_every_structural_rule(
    algorithm: Algorithm, seed: int
) -> None:
    generator = build(seed=seed, algorithm=algorithm)
    assert_coherent_walls(generator)
    assert_fully_connected(generator)
    assert_no_3x3_open_area(generator)


@pytest.mark.parametrize("algorithm", _ALGORITHMS)
@pytest.mark.parametrize("size", [(20, 15), (25, 19), (31, 23)])
def test_board_has_no_dead_end(
    algorithm: Algorithm, size: tuple[int, int]
) -> None:
    """The headline bonus: braiding must leave zero dead ends.

    Before the "42" glyph grew its dead-end alcove fill, the pocket under
    the '2' diagonal was walled in on three sides and left *every* large
    enough board with one permanent, unbraidable dead end.
    """
    width, height = size
    generator = build(width=width, height=height, seed=7, algorithm=algorithm)
    assert generator.pattern_cells, "this size should fit the '42'"
    assert count_dead_ends(generator) == 0


@pytest.mark.parametrize("seed", range(12))
def test_dead_ends_are_rare_across_many_seeds(seed: int) -> None:
    """Zero dead ends is the target; the "no 3x3 open area" rule can very
    occasionally make one unavoidable, so this bounds it rather than
    demanding perfection."""
    assert count_dead_ends(build(seed=seed)) <= 1


@pytest.mark.parametrize("algorithm", _ALGORITHMS)
@pytest.mark.parametrize("seed", [1, 2, 3])
def test_two_independent_entry_exit_routes(
    algorithm: Algorithm, seed: int
) -> None:
    """Menger's theorem: two edge-disjoint paths means no single wall
    removal can cut the entry off from the exit."""
    generator = build(seed=seed, algorithm=algorithm)
    routes = generator._edge_disjoint_paths(
        generator.entry, generator.exit, cap=2
    )
    assert routes >= 2


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_corners_and_centre_stay_open(seed: int) -> None:
    generator = build(seed=seed)
    for cell in generator._corner_cells() + generator._centre_cells():
        assert cell not in generator.pattern_cells
        assert degree(generator, *cell) >= 2, f"{cell} is not a corridor"


def test_solution_is_a_real_walkable_path() -> None:
    generator = build(seed=11)
    cells = generator.solve_cells()
    assert cells[0] == generator.entry
    assert cells[-1] == generator.exit
    letters = generator.solve()
    assert len(cells) == len(letters) + 1
    assert all(letter in "NESW" for letter in letters)
    # Consecutive cells must be adjacent and never a blocked "42" cell.
    for (x, y), (nx, ny) in zip(cells, cells[1:]):
        assert abs(nx - x) + abs(ny - y) == 1
        assert (nx, ny) not in generator.pattern_cells


def test_pattern_cells_are_fully_walled_off() -> None:
    generator = build(seed=3)
    assert generator.pattern_cells
    for (x, y) in generator.pattern_cells:
        assert generator.grid[y][x] == 0b1111


def test_reproducible_with_same_seed() -> None:
    assert build(seed=555).grid == build(seed=555).grid


def test_regenerate_changes_the_maze_and_records_the_seed() -> None:
    generator = build(seed=1)
    before = [row[:] for row in generator.grid]
    generator.regenerate(seed=2)
    assert generator.seed == 2
    assert generator.grid != before


def test_draw_pattern_false_leaves_no_blocked_cells() -> None:
    generator = MazeGenerator(
        width=20, height=15, entry=(0, 0), exit=(19, 14),
        perfect=False, seed=1, draw_pattern=False,
    )
    generator.generate()
    assert generator.pattern_cells == set()
    assert_fully_connected(generator)


def test_small_board_still_valid() -> None:
    """Too small for the '42', but every structural rule must still hold."""
    generator = build(width=5, height=5, seed=4)
    assert generator.warnings  # the pattern was skipped, and said so
    assert_coherent_walls(generator)
    assert_fully_connected(generator)
    assert_no_3x3_open_area(generator)


def test_solve_before_generate_raises() -> None:
    generator = MazeGenerator(width=10, height=10, entry=(0, 0), exit=(9, 9))
    with pytest.raises(MazeGenerationError, match="generate"):
        generator.solve()


@pytest.mark.parametrize(
    "kwargs",
    [
        {"width": 4, "height": 10},                           # below MIN_SIZE
        {"width": 10, "height": 4},                           # below MIN_SIZE
        {"width": 400, "height": 10},                         # above MAX_SIZE
        {"width": 10, "height": 10, "exit": (99, 0)},         # out of bounds
        {"width": 10, "height": 10, "exit": (0, 0)},          # exit == entry
        {"width": 10, "height": 10, "algorithm": "kruskal"},  # bad algorithm
    ],
)
def test_invalid_parameters_raise(kwargs: dict[str, object]) -> None:
    params: dict[str, object] = {
        "width": 10, "height": 10, "entry": (0, 0), "exit": (9, 9),
    }
    params.update(kwargs)
    with pytest.raises(MazeGenerationError):
        MazeGenerator(**params)  # type: ignore[arg-type]


def test_repr_is_informative() -> None:
    text = repr(build(seed=9))
    assert "pacman" in text and "seed=9" in text
