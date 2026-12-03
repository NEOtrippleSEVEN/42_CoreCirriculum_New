"""Defines the small pixel-art bitmaps used to draw a visible "42" inside
the maze using fully closed (blocked) cells, as required by the subject.

The digits are described as tiny 5x7 dot-matrix glyphs. A '1' pixel means
"this cell must be fully walled off"; a '0' pixel means "leave this cell
alone, it stays part of the normal, walkable maze".
"""

from __future__ import annotations

Coordinate = tuple[int, int]

# 5 columns x 7 rows dot-matrix digits. '1' = blocked pixel, '0' = gap.
# Both glyphs are deliberately drawn "open": no pixel of background is
# ever fully enclosed by '1's, so _fill_enclosed_holes() below has
# nothing to repair. The "2" does still leave one single-entrance pocket
# under its diagonal stroke, which _fill_dead_end_alcoves() fills in -
# that costs the glyph exactly one pixel and keeps it legible.
_DIGIT_FOUR = (
    "10001",
    "10001",
    "10001",
    "11111",
    "00001",
    "00001",
    "00001",
)

_DIGIT_TWO = (
    "01110",
    "10001",
    "00001",
    "00010",
    "00100",
    "01000",
    "11111",
)

_GAP_COLUMNS = 1  # blank column separating the two digits

# Minimum comfortable margin (in cells) kept free between the glyph and
# the outer border of the maze on every side.
_DEFAULT_MARGIN = 2


def _digit_offsets(rows: tuple[str, ...]) -> set[Coordinate]:
    """Return the (col, row) positions of every "on" pixel in a glyph."""
    return {
        (col, row)
        for row, line in enumerate(rows)
        for col, pixel in enumerate(line)
        if pixel == "1"
    }


def pattern_shape() -> tuple[int, int, set[Coordinate]]:
    """Describe the combined "42" glyph.

    Returns:
        A tuple ``(width, height, offsets)`` where ``offsets`` is the set
        of ``(col, row)`` positions - relative to the glyph's own
        top-left corner - that must become fully closed cells.
    """
    four = _digit_offsets(_DIGIT_FOUR)
    four_width = len(_DIGIT_FOUR[0])
    two = {
        (col + four_width + _GAP_COLUMNS, row)
        for (col, row) in _digit_offsets(_DIGIT_TWO)
    }
    width = four_width + _GAP_COLUMNS + len(_DIGIT_TWO[0])
    height = len(_DIGIT_FOUR)
    return width, height, four | two


def pattern_cells_for(
    width: int,
    height: int,
    entry: Coordinate,
    exit: Coordinate,
    warnings: list[str],
    margin: int = _DEFAULT_MARGIN,
) -> set[Coordinate]:
    """Compute which (x, y) grid cells must be fully closed to draw a "42"
    roughly at the centre of a ``width`` x ``height`` maze.

    If the maze is too small to fit the pattern with a comfortable margin,
    or if the pattern would land on the entry or the exit cell, the
    pattern is skipped entirely and a human-readable message describing
    why is appended to ``warnings`` (the subject requires this to be
    printed on the console).

    Args:
        width: Maze width, in cells.
        height: Maze height, in cells.
        entry: The maze's entry coordinate, used to avoid a conflict.
        exit: The maze's exit coordinate, used to avoid a conflict.
        warnings: A list that this function may append messages to.
        margin: Minimum free cells kept between the glyph and the border.

    Returns:
        A set of ``(x, y)`` cells to fully wall off, possibly empty.
    """
    glyph_width, glyph_height, offsets = pattern_shape()
    min_width = glyph_width + 2 * margin
    min_height = glyph_height + 2 * margin
    if width < min_width or height < min_height:
        warnings.append(
            "the '42' pattern was skipped because the maze is too small to "
            f"fit it (needs at least {min_width}x{min_height} cells, got "
            f"{width}x{height})"
        )
        return set()

    offset_x = (width - glyph_width) // 2
    offset_y = (height - glyph_height) // 2
    cells = {(offset_x + col, offset_y + row) for (col, row) in offsets}

    # The exact centre cell must stay an open corridor in "Pac-Man" mode
    # (and keeping it open never hurts in perfect mode either), so it is
    # never allowed to be part of the pattern. Note that the four grid
    # corners can never collide with the glyph: with margin >= 1 the
    # glyph's bounding box never reaches column 0/width-1 or row
    # 0/height-1, where the corners always sit.
    cells.discard((width // 2, height // 2))

    if entry in cells or exit in cells:
        warnings.append(
            "the '42' pattern was skipped because it would overlap the "
            "entry or the exit cell"
        )
        return set()

    # A digit's outline can enclose tiny pockets of background pixels
    # (e.g. inside the curve of the "4"). Such a pocket would have no
    # possible exit at all, breaking full connectivity. Fold every
    # unreachable pocket into the blocked pattern instead, guaranteeing
    # every remaining open cell can always reach the rest of the maze.
    cells = _fill_enclosed_holes(width, height, cells, entry)

    # A pocket does not have to be *fully* enclosed to cause trouble: a
    # cell walled in on three sides has only one way in and out, so it is
    # a dead end that braiding can never remove (and, if it happens to be
    # the entry or the exit, it also makes two independent routes
    # impossible). Fold those alcoves into the pattern as well.
    cells = _fill_dead_end_alcoves(width, height, cells)

    if entry in cells or exit in cells:  # pragma: no cover
        warnings.append(
            "the '42' pattern was skipped because it would overlap the "
            "entry or the exit cell"
        )
        return set()

    return cells


def _fill_enclosed_holes(
    width: int, height: int, cells: set[Coordinate], seed: Coordinate
) -> set[Coordinate]:
    """Fold every open cell unreachable from seed (without crossing
    cells) into cells, so no isolated pocket can ever remain."""
    reachable = {seed}
    stack = [seed]
    while stack:
        x, y = stack.pop()
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            neighbour = (x + dx, y + dy)
            nx, ny = neighbour
            if 0 <= nx < width and 0 <= ny < height:
                if neighbour not in cells and neighbour not in reachable:
                    reachable.add(neighbour)
                    stack.append(neighbour)
    every_open_cell = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if (x, y) not in cells
    }
    holes = every_open_cell - reachable
    return cells | holes


def _walkable_neighbours(
    x: int, y: int, width: int, height: int, blocked: set[Coordinate]
) -> int:
    """Count the in-grid, non-blocked neighbours of ``(x, y)``."""
    return sum(
        1
        for (nx, ny) in ((x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y))
        if 0 <= nx < width and 0 <= ny < height and (nx, ny) not in blocked
    )


def _fill_dead_end_alcoves(
    width: int, height: int, cells: set[Coordinate]
) -> set[Coordinate]:
    """Fold every open cell with at most one walkable neighbour into cells.

    A cell walled in on three sides by the pattern has exactly one
    possible open wall, so it is a dead end *by construction*: no amount
    of braiding can ever give it a second exit. The bottom-left pocket of
    the "2" glyph, under its diagonal stroke, is exactly such a cell, and
    it made every large enough Pac-Man board keep one permanent dead end.

    Blocking those cells outright removes the dead end and only thickens
    the glyph very slightly. The loop repeats because blocking one cell
    can turn its neighbour into a new alcove.
    """
    blocked = set(cells)
    changed = True
    while changed:
        changed = False
        for y in range(height):
            for x in range(width):
                if (x, y) in blocked:
                    continue
                if _walkable_neighbours(x, y, width, height, blocked) <= 1:
                    blocked.add((x, y))
                    changed = True
    return blocked
