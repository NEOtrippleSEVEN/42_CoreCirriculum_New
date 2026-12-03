"""Interactive terminal renderer for A-Maze-ing mazes.

Draws the maze using Unicode box-drawing characters and, when the output
is a real terminal, ANSI colours. Provides the small interactive menu
required by the subject (chapter V): regenerate, show/hide the shortest
path, and rotate wall / "42" pattern colours.
"""

from __future__ import annotations

import sys
from typing import Callable, Optional

from mazegen import Direction, MazeGenerator

Coordinate = tuple[int, int]

_RESET = "\033[0m"
_CLEAR_SCREEN = "\033[2J\033[H"

_PALETTE = [
    "\033[97m", "\033[96m", "\033[92m",
    "\033[93m", "\033[95m", "\033[91m",
]
_PALETTE_NAMES = ["white", "cyan", "green", "yellow", "magenta", "red"]

_ENTRY_COLOUR = "\033[95m"
_EXIT_COLOUR = "\033[91m"
_PATH_COLOUR = "\033[96m"

# Unicode box-drawing lookup table, indexed by a 4-bit mask:
# bit0=up, bit1=right, bit2=down, bit3=left.
_CORNER_CHARS = " ╵╶└╷│┌├╴┘─┴┐┤┬┼"


def _supports_colour() -> bool:
    """Return True when stdout is a real terminal (safe to use ANSI codes)."""
    return sys.stdout.isatty()


def _colourise(text: str, colour: str, enabled: bool) -> str:
    """Wrap text in an ANSI colour code, unless colour output is disabled."""
    if not enabled or not colour:
        return text
    return f"{colour}{text}{_RESET}"


class MazeRenderer:
    """Renders a :class:`MazeGenerator`'s grid as coloured Unicode-art."""

    def __init__(self, generator: MazeGenerator) -> None:
        self.generator = generator
        self.show_path = False
        self.wall_colour_index = 0
        self.pattern_colour_index = 4  # start on magenta, distinct from walls
        self.colour_enabled = _supports_colour()

    def wall_colour(self) -> str:
        """Return the currently selected wall colour's ANSI code."""
        return _PALETTE[self.wall_colour_index]

    def pattern_colour(self) -> str:
        """Return the currently selected '42' pattern colour's ANSI code."""
        return _PALETTE[self.pattern_colour_index]

    def render(self) -> str:
        """Return the full multi-line rendering of the current maze."""
        gen = self.generator
        height = gen.height

        v_wall, h_wall = self._wall_segments()
        corner_char = self._corner_grid(v_wall, h_wall)
        path_cells = set(gen.solve_cells()) if self.show_path else set()

        wall_colour = self.wall_colour()
        rows: list[str] = []
        for gy in range(height + 1):
            rows.append(self._wall_row(gy, corner_char, h_wall, wall_colour))
            if gy < height:
                rows.append(
                    self._cell_row(gy, v_wall, wall_colour, path_cells)
                )
        return "\n".join(rows)

    def legend(self) -> str:
        """Return a single-line legend describing the on-screen markers."""
        enabled = self.colour_enabled
        parts = [
            _colourise("██", _ENTRY_COLOUR, enabled) + " entry",
            _colourise("██", _EXIT_COLOUR, enabled) + " exit",
            _colourise("██", self.pattern_colour(), enabled) + " '42' pattern",
        ]
        if self.show_path:
            parts.append(
                _colourise("··", _PATH_COLOUR, enabled) + " shortest path"
            )
        return "   ".join(parts)

    # ------------------------------------------------------------------
    # Internal rendering helpers
    # ------------------------------------------------------------------
    def _wall_segments(self) -> tuple[list[list[bool]], list[list[bool]]]:
        """Compute which vertical/horizontal wall segments are present.

        Returns:
            ``(v_wall, h_wall)`` where ``v_wall[y][gx]`` is True if there
            is a vertical wall segment at column-line ``gx`` on row
            ``y``, and ``h_wall[gy][x]`` is True if there is a horizontal
            wall segment at row-line ``gy`` on column ``x``.
        """
        gen = self.generator
        width, height = gen.width, gen.height
        v_wall = [[False] * (width + 1) for _ in range(height)]
        h_wall = [[False] * width for _ in range(height + 1)]
        for y in range(height):
            for x in range(width):
                cell = gen.grid[y][x]
                if cell & Direction.WEST:
                    v_wall[y][x] = True
                if cell & Direction.EAST:
                    v_wall[y][x + 1] = True
                if cell & Direction.NORTH:
                    h_wall[y][x] = True
                if cell & Direction.SOUTH:
                    h_wall[y + 1][x] = True
        return v_wall, h_wall

    def _corner_grid(
        self, v_wall: list[list[bool]], h_wall: list[list[bool]]
    ) -> list[list[str]]:
        """Pick the right box-drawing character for every grid corner."""
        width, height = self.generator.width, self.generator.height
        corner_char = [[" "] * (width + 1) for _ in range(height + 1)]
        for gy in range(height + 1):
            for gx in range(width + 1):
                mask = 0
                if gy > 0 and v_wall[gy - 1][gx]:
                    mask |= 1  # a segment goes up from this corner
                if gx < width and h_wall[gy][gx]:
                    mask |= 2  # a segment goes right
                if gy < height and v_wall[gy][gx]:
                    mask |= 4  # a segment goes down
                if gx > 0 and h_wall[gy][gx - 1]:
                    mask |= 8  # a segment goes left
                corner_char[gy][gx] = _CORNER_CHARS[mask]
        return corner_char

    def _wall_row(
        self,
        gy: int,
        corner_char: list[list[str]],
        h_wall: list[list[bool]],
        wall_colour: str,
    ) -> str:
        """Render the wall-and-corners row above cell-row gy."""
        width = self.generator.width
        enabled = self.colour_enabled
        parts = []
        for gx in range(width):
            parts.append(_colourise(corner_char[gy][gx], wall_colour, enabled))
            segment = "──" if h_wall[gy][gx] else "  "
            parts.append(_colourise(segment, wall_colour, enabled))
        parts.append(_colourise(corner_char[gy][width], wall_colour, enabled))
        return "".join(parts)

    def _cell_row(
        self,
        y: int,
        v_wall: list[list[bool]],
        wall_colour: str,
        path_cells: set[Coordinate],
    ) -> str:
        """Render the vertical-walls-and-content row for cell-row y."""
        width = self.generator.width
        enabled = self.colour_enabled
        parts = []
        for x in range(width):
            segment = "│" if v_wall[y][x] else " "
            parts.append(_colourise(segment, wall_colour, enabled))
            parts.append(self._cell_content(x, y, path_cells))
        last = "│" if v_wall[y][width] else " "
        parts.append(_colourise(last, wall_colour, enabled))
        return "".join(parts)

    def _cell_content(
        self, x: int, y: int, path_cells: set[Coordinate]
    ) -> str:
        """Return the 2-character content shown inside cell (x, y)."""
        gen = self.generator
        enabled = self.colour_enabled
        if (x, y) in gen.pattern_cells:
            return _colourise("██", self.pattern_colour(), enabled)
        if (x, y) == gen.entry:
            return _colourise("██", _ENTRY_COLOUR, enabled)
        if (x, y) == gen.exit:
            return _colourise("██", _EXIT_COLOUR, enabled)
        if (x, y) in path_cells:
            return _colourise("··", _PATH_COLOUR, enabled)
        return "  "


def run_interactive_display(
    generator: MazeGenerator,
    on_regenerate: Optional[Callable[[MazeGenerator], None]] = None,
) -> None:
    """Run the terminal menu: render the maze and let the user regenerate
    it, toggle the shortest-path overlay, or cycle through colours.

    Args:
        generator: An already-generated maze to display and interact
            with.
        on_regenerate: Optional callback invoked with the generator after
            every successful regeneration, so the caller can keep the
            output file in sync with what is on screen.
    """
    renderer = MazeRenderer(generator)
    notes: list[str] = []
    while True:
        _print_frame(renderer, notes)
        notes = []
        try:
            choice = input("Choice? (1-5): ").strip()
        except EOFError:
            print()
            return

        if choice == "1":
            generator.regenerate()
            notes = list(generator.warnings)
            if on_regenerate is not None:
                try:
                    on_regenerate(generator)
                except OSError as exc:
                    notes.append(f"could not update the output file: {exc}")
        elif choice == "2":
            renderer.show_path = not renderer.show_path
        elif choice == "3":
            renderer.wall_colour_index = (
                renderer.wall_colour_index + 1
            ) % len(_PALETTE)
        elif choice == "4":
            renderer.pattern_colour_index = (
                renderer.pattern_colour_index + 1
            ) % len(_PALETTE)
        elif choice == "5":
            print("Bye!")
            return
        else:
            print("Please choose a number between 1 and 5.")
            input("Press Enter to continue...")


def _print_frame(renderer: MazeRenderer, notes: list[str]) -> None:
    """Clear the screen (if possible) and print the maze, legend and menu.

    ``notes`` is printed *after* the screen is cleared, so messages
    produced by the previous menu action stay readable instead of being
    wiped by the very next redraw.
    """
    if renderer.colour_enabled:
        print(_CLEAR_SCREEN, end="")
    print(renderer.render())
    print()
    print(renderer.legend())
    for message in notes:
        print(f"Note: {message}")
    print()
    print("=== A-Maze-ing ===")
    print("1. Re-generate a new maze")
    path_state = "shown" if renderer.show_path else "hidden"
    print(f"2. Show / Hide the shortest path [{path_state}]")
    wall_name = _PALETTE_NAMES[renderer.wall_colour_index]
    pattern_name = _PALETTE_NAMES[renderer.pattern_colour_index]
    print(f"3. Rotate the wall colours [{wall_name}]")
    print(f"4. Rotate the '42' pattern colour [{pattern_name}]")
    print("5. Quit")
