# mazegen

A small, dependency-free, seed-reproducible 2D grid maze generator,
built for the 42 "A-Maze-ing" project.

It can build:

- a **perfect** maze (a spanning tree: exactly one path between any two
  cells, no loops), or
- a **Pac-Man-style** board: fully connected, at least two independent
  routes between the entry and the exit, no large (3x3+) open areas,
  and - by default - as close to zero dead ends as possible.

Every maze also contains a small, deliberately blocked-off area shaped
like "42", unless the maze is too small to fit it or it would overlap
the entry/exit cell (in which case it is silently skipped and a message
is added to `warnings`).

## Installation

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

## Basic usage

```python
from mazegen import MazeGenerator

generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    perfect=False,   # False -> Pac-Man style board, True -> perfect maze
)
generator.generate()
```

## Passing custom parameters

```python
generator = MazeGenerator(
    width=30,
    height=20,
    entry=(0, 0),
    exit=(29, 19),
    perfect=True,
    seed=1234,              # reuse this seed to get the exact same maze back
    draw_pattern=True,      # set to False to disable the "42" easter egg
    algorithm="prim",       # "backtracker" (default) or "prim"
)
generator.generate()
print(generator.seed)      # always readable, even if you didn't pass one

generator.regenerate()          # brand new random maze, same parameters
generator.regenerate(seed=42)   # brand new maze with a specific seed
```

## Accessing the generated structure

```python
generator.width, generator.height   # dimensions
generator.grid[y][x]                # 4-bit mask of closed walls for cell (x, y):
                                     #   bit0=North bit1=East bit2=South bit3=West
generator.pattern_cells              # set of (x, y) cells forming the "42"
generator.warnings                   # list[str], e.g. if the pattern was skipped
```

## Accessing a solution

```python
generator.solve()          # -> ['E', 'S', 'S', ...] shortest path as N/E/S/W letters
generator.solve_cells()    # -> [(0, 0), (1, 0), (1, 1), ...] the same path as cells
```

## License

See `LICENSE.md` at the root of the source repository (MIT). It
explicitly allows reuse and distribution of this module in later
projects.
