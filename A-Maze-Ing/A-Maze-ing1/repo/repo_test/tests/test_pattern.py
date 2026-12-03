"""Tests for mazegen/pattern.py."""

from __future__ import annotations

from mazegen import MazeGenerator
from mazegen.pattern import pattern_cells_for


def test_pattern_present_for_a_large_enough_maze() -> None:
    warnings: list[str] = []
    cells = pattern_cells_for(20, 15, (0, 0), (19, 14), warnings)
    assert cells
    assert not warnings


def test_pattern_skipped_when_maze_too_small() -> None:
    warnings: list[str] = []
    cells = pattern_cells_for(5, 5, (0, 0), (4, 4), warnings)
    assert cells == set()
    assert any("too small" in message for message in warnings)


def test_pattern_skipped_when_overlapping_entry() -> None:
    # First compute where the pattern lands for a maze just big enough
    # to fit it, then place the entry exactly on one of its cells to
    # force a genuine overlap (rather than guessing a coordinate that
    # might land on an always-open gap pixel between the two digits).
    baseline_warnings: list[str] = []
    baseline = pattern_cells_for(15, 11, (0, 0), (14, 10), baseline_warnings)
    assert baseline, "sanity check: the pattern should normally fit here"
    overlapping_entry = next(iter(baseline))

    warnings: list[str] = []
    cells = pattern_cells_for(15, 11, overlapping_entry, (14, 10), warnings)
    assert cells == set()
    assert any("overlap" in message for message in warnings)


def test_pattern_never_blocks_the_centre_cell() -> None:
    for width, height in [(20, 15), (21, 13), (16, 12), (30, 30)]:
        warnings: list[str] = []
        cells = pattern_cells_for(
            width, height, (0, 0), (width - 1, height - 1), warnings
        )
        assert (width // 2, height // 2) not in cells


def test_pattern_has_no_single_entrance_alcove() -> None:
    """Regression test: the pocket under the '2' glyph's diagonal stroke
    used to be walled in on three sides. Such a cell has exactly one
    possible opening, so it is a dead end that braiding can never remove -
    which left every large enough Pac-Man board with one permanent dead
    end, and made two independent routes impossible if the entry or the
    exit happened to land there."""
    for width, height in [(15, 11), (20, 15), (21, 21), (30, 30), (40, 25)]:
        warnings: list[str] = []
        cells = pattern_cells_for(
            width, height, (0, 0), (width - 1, height - 1), warnings
        )
        assert cells, "the pattern should fit at this size"
        for y in range(height):
            for x in range(width):
                if (x, y) in cells:
                    continue
                walkable = sum(
                    1
                    for (nx, ny) in (
                        (x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)
                    )
                    if 0 <= nx < width
                    and 0 <= ny < height
                    and (nx, ny) not in cells
                )
                assert walkable >= 2, (
                    f"({x},{y}) is a forced dead end in "
                    f"{width}x{height}"
                )


def test_pattern_still_fits_its_bounding_box() -> None:
    """Filling alcoves must thicken the glyph, never make it sprawl."""
    warnings: list[str] = []
    cells = pattern_cells_for(20, 15, (0, 0), (19, 14), warnings)
    xs = [x for x, _ in cells]
    ys = [y for _, y in cells]
    assert max(xs) - min(xs) + 1 == 11
    assert max(ys) - min(ys) + 1 == 7


def test_pattern_has_no_enclosed_holes_via_generator() -> None:
    """Regression test: an earlier '4' glyph had a background pixel fully
    enclosed by blocked pixels, which made full connectivity impossible."""
    gen = MazeGenerator(
        width=20, height=15, entry=(0, 0), exit=(19, 14),
        perfect=False, seed=1,
    )
    gen.generate()  # would raise MazeGenerationError if a pocket existed
    assert gen.pattern_cells
