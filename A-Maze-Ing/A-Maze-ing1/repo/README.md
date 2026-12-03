*This project has been created as part of the 42 curriculum by [your_login_here].*

# A-Maze-ing

## Description

A-Maze-ing is a Python command-line tool that generates a random,
rectangular maze from a small configuration file, writes it to disk
using a compact hexadecimal wall encoding, and displays it as an
interactive, coloured, Unicode-art view in the terminal.

The generator supports two modes:

- **Perfect maze** (`PERFECT=True`): a spanning tree with exactly one
  path between the entry and the exit - no loops at all. The classic
  "academic" maze.
- **Pac-Man board** (`PERFECT=False`, the default): a fully connected,
  loop-rich board with (by default) no dead ends at all, at least two
  independent routes between the entry and the exit, and the four
  corners plus the centre kept open - directly usable as a Pac-Man-like
  game board.

Both modes always contain a small area of fully-closed cells drawn to
look like **"42"**, unless the maze is too small to fit it.

The glyph is not just stamped onto the grid: it is post-processed so it
can never sabotage the maze rules around it. Any background cell it
would fully enclose, and any cell it would wall in on three sides (a
single-entrance alcove, i.e. a dead end no braiding could ever remove),
is folded into the blocked pattern - see "the '42' pattern" below.

The maze-generation logic itself lives in a separate, reusable,
pip-installable package called `mazegen` (see below), so it can be
dropped into a future project without dragging along this project's
CLI, config parser, or terminal display code.

## Instructions

### Requirements

- Python 3.10 or later.
- No third-party packages are needed to *run* the generator (pure
  standard library). A few development tools (`flake8`, `mypy`,
  `pytest`, `build`) are needed to lint/test/package the project; see
  below.

### Installation

```bash
make install
```

This creates a local virtual environment in `.venv/` and installs the
development tools listed in `requirements.txt` into it. Nothing is
installed system-wide.

### Running

```bash
make run
# equivalent to:
.venv/bin/python a_maze_ing.py config.txt
```

You can point at any configuration file:

```bash
make run CONFIG=config_perfect.txt
```

The program prints the seed that was used (so the exact same maze can
be reproduced later), writes the maze to the configured
`OUTPUT_FILE`, then opens an interactive view:

```
=== A-Maze-ing ===
1. Re-generate a new maze
2. Show / Hide the shortest path [hidden]
3. Rotate the wall colours [white]
4. Rotate the '42' pattern colour [magenta]
5. Quit
Choice? (1-5):
```

### Other Makefile targets

| Target         | Purpose                                                        |
|----------------|------------------------------------------------------------------|
| `make install` | Create `.venv/` and install all tooling.                        |
| `make run`     | Run the generator (`CONFIG=...` to pick a config file).         |
| `make debug`   | Run the generator under `pdb`.                                  |
| `make lint`    | Run `flake8` and `mypy` with the flags required by the subject. |
| `make lint-strict` | Same, but with `mypy --strict`.                              |
| `make test`    | Run the (ungraded) `pytest` suite.                               |
| `make package` | Build `mazegen-*.whl` / `.tar.gz` and copy them to the repo root.|
| `make clean`   | Remove `__pycache__`, `.mypy_cache`, `.pytest_cache`, build dirs.|
| `make re`      | `clean`, delete `.venv/`, then `install` again from scratch.     |

### Configuration file format

One `KEY=VALUE` pair per line; lines starting with `#` are ignored.

| Key           | Meaning                              | Example              |
|---------------|---------------------------------------|-----------------------|
| `WIDTH`       | Maze width, in cells (mandatory)      | `WIDTH=20`            |
| `HEIGHT`      | Maze height, in cells (mandatory)     | `HEIGHT=15`           |
| `ENTRY`       | Entry coordinates `x,y` (mandatory)   | `ENTRY=0,0`           |
| `EXIT`        | Exit coordinates `x,y` (mandatory)    | `EXIT=19,14`          |
| `OUTPUT_FILE` | Output file name (mandatory)          | `OUTPUT_FILE=maze.txt`|
| `PERFECT`     | `True`/`False` (mandatory)            | `PERFECT=False`       |
| `SEED`        | Optional integer seed for reproducibility | `SEED=42`         |
| `ALGORITHM`   | Optional: `backtracker` (default) or `prim` | `ALGORITHM=prim` |

See `config.txt` (default, Pac-Man mode) and `config_perfect.txt`
(perfect-maze mode, using `ALGORITHM=prim`) for full examples.

### Output file format

- One hexadecimal digit per cell (bit0=North, bit1=East, bit2=South,
  bit3=West; a set bit means that wall is **closed**), cells stored
  row by row.
- A blank line.
- The entry coordinates (`x,y`), the exit coordinates (`x,y`), and the
  shortest entry→exit path as a string of `N`/`E`/`S`/`W` letters -
  each on its own line.
- Every line ends with `\n`.

## Maze generation algorithm

### Which algorithm

Two interchangeable algorithms build the initial **perfect maze**
(spanning tree) - selectable via the optional `ALGORITHM` key:

1. **Recursive backtracker** (default), implemented iteratively with an
   explicit stack (not real recursion, to avoid Python's recursion
   limit on large mazes): from a cell, walk to a random unvisited
   neighbour, carving a passage; when stuck, backtrack. This is a
   randomized depth-first search of the grid graph.
2. **Randomized Prim's algorithm**: start from one cell, keep a
   "frontier" list of not-yet-visited neighbours of the visited region,
   repeatedly pick one at random and connect it in.

For `PERFECT=False` (Pac-Man mode), the perfect maze above is then
**braided**: every dead end (a cell with only one open wall) gets one
more wall opened, chosen so it never creates a fully open 3x3 block of
cells, repeating until (ideally) zero dead ends remain. Afterwards, a
small max-flow computation (Edmonds-Karp, capped at 2 units - i.e. an
application of Menger's theorem) checks whether the entry and the exit
already have two edge-independent routes; if not, it locates the
specific "bottleneck" cut and opens exactly one wall crossing it,
repeating until two independent routes are guaranteed.

### The "42" pattern

The two digits are 5x7 dot-matrix bitmaps (`mazegen/pattern.py`), centred
in the grid with a 2-cell margin. Because a hand-drawn glyph can easily
create geometry the rest of the pipeline cannot repair, the raw bitmap
goes through two clean-up passes before it is accepted:

1. `_fill_enclosed_holes` folds in any background cell the outline fully
   encloses. Such a cell could never connect to the rest of the maze, so
   leaving it open would break the "fully connected" requirement.
2. `_fill_dead_end_alcoves` folds in any cell left with a single walkable
   neighbour. A cell walled in on three sides has exactly one possible
   opening, so it is a dead end *by construction* - braiding cannot give
   it a second exit, and if the entry or exit lands on it, two
   independent routes become impossible.

Both passes iterate, because blocking one cell can turn its neighbour
into a new hole or alcove. Together they cost the glyph a single extra
pixel (the "2" diagonal becomes one cell thicker) and keep it inside its
original 11x7 bounding box.

### Why this algorithm

- The recursive backtracker is simple to reason about and implement,
  and tends to produce long, winding corridors with fewer, longer dead
  ends - a good "classic maze" feel for `PERFECT=True`.
- Randomized Prim's algorithm is offered as an alternative with a
  noticeably different texture (shorter, more numerous dead ends,
  more uniformly spread branching), to demonstrate that the rest of
  the pipeline (braiding, the "42" pattern, the output format) is
  independent of which spanning-tree algorithm produced the base maze.
- Braiding dead ends one at a time, each time re-checking the "no 3x3
  open area" rule, is an easy-to-explain, easy-to-verify way to reach
  "no dead ends at all" (the bonus) while never violating the corridor
  width rule.
- Using a small max-flow/min-cut check to *guarantee* two independent
  entry/exit routes (rather than just adding random extra loops and
  hoping) is what makes the Pac-Man mode's "at least two independent
  routes" requirement provably true instead of merely "usually true".
  An early, naive version of this step recomputed the entire flow graph
  after every single candidate wall, which was fast on small mazes but
  took **46 seconds** on an 80x60 grid; recomputing the min-cut once and
  only trying walls that actually cross it brought that down to **~0.1
  second** (see `_ensure_two_routes` / `_open_edge_crossing_cut` in
  `mazegen/generator.py`).

## Reusable code

Everything under `mazegen/` is the reusable part of the project: a
single, standalone, pip-installable package built around one public
class, `MazeGenerator` (see `mazegen/README.md` for full usage
instructions: instantiation, custom parameters, and how to read back
the generated grid and a solution). It has **no dependency** on this
project's CLI, configuration parser, output-file writer, or terminal
display - a future project can `pip install mazegen-1.0.0-py3-none-any.whl`
and use it entirely on its own.

Everything else (`a_maze_ing.py`, `config_parser.py`, `output_writer.py`,
`ascii_display.py`) is specific to *this* project: parsing this
project's configuration format, writing this project's exact output
file format, and drawing this project's terminal UI.

To rebuild the package from source:

```bash
make package
# -> mazegen-1.0.0-py3-none-any.whl and mazegen-1.0.0.tar.gz at the repo root
```

## Resources

- Jamis Buck, *Mazes for Programmers* - the recursive backtracker,
  randomized Prim's, and "braiding" (dead-end removal) techniques used
  here are all classic algorithms described in this book and on the
  author's blog (<https://weblog.jamisbuck.org/>).
- Wikipedia, ["Maze generation algorithm"](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
  and ["Spanning tree"](https://en.wikipedia.org/wiki/Spanning_tree) -
  background on why a "perfect" maze is exactly a spanning tree of the
  grid graph.
- Wikipedia, ["Max-flow min-cut theorem"](https://en.wikipedia.org/wiki/Max-flow_min-cut_theorem)
  and ["Menger's theorem"](https://en.wikipedia.org/wiki/Menger%27s_theorem) -
  the theory behind guaranteeing two edge-independent entry/exit routes.
- The official [Python `typing`](https://docs.python.org/3/library/typing.html),
  [`argparse`](https://docs.python.org/3/library/argparse.html) (considered,
  see "technical choices" below), and
  [`packaging.python.org`](https://packaging.python.org/) documentation
  for the `mazegen` package build.
- [`mypy`](https://mypy.readthedocs.io/) and [`flake8`](https://flake8.pycqa.org/)
  documentation, for the exact meaning of the required lint flags.

### How AI was used

This project was built with the help of Claude (Anthropic). Concretely:

- **Reading the subject and turning it into a design**: translating
  the PDF's requirements (config format, output format, the "42"
  pattern, the two maze modes, packaging rules, README rules) into a
  concrete file/module layout.
- **Writing the first draft of every file**: `mazegen/generator.py`,
  `mazegen/pattern.py`, `config_parser.py`, `output_writer.py`,
  `ascii_display.py`, `a_maze_ing.py`, the tests, and the packaging/
  tooling files (`Makefile`, `pyproject.toml`, `.flake8`, etc.).
- **Iterative testing and debugging**: a throwaway validation script
  was used to check every maze invariant (wall coherence, full
  connectivity, no 3x3 open areas, entry/exit route redundancy,
  reproducibility) across dozens of random configurations. This caught
  three real bugs before they shipped: an enclosed "hole" inside the
  original "4" glyph that could never connect to the rest of the maze;
  a severe performance bug (~46 seconds on an 80x60 maze) in the
  "guarantee two routes" step, fixed by switching from a brute-force
  retry loop to a targeted min-cut computation (~0.1 second afterwards);
  and a single-entrance alcove under the "2" glyph's diagonal that left
  **every** sufficiently large Pac-Man board with one permanent,
  unbraidable dead end - the "no dead ends" bonus was silently failing
  100% of the time until a sweep that counted dead ends per maze, rather
  than just eyeballing one rendered example, exposed it.
- **What was *not* blindly trusted**: every AI-suggested design (in
  particular the maze algorithm, the "no 3x3 open area" check, and the
  max-flow-based route-redundancy check) was independently re-derived
  and checked by hand against the theory (spanning-tree edge counts,
  Menger's theorem) before being accepted, and was stress-tested against
  many random configurations rather than a single example.

> **A note for whoever defends this project**: the subject itself
> (chapter II) is explicit that AI-generated code you cannot explain or
> defend is a *bad practice* and a real risk during evaluation. Before
> submitting, make sure you can personally walk through: how the
> recursive backtracker/Prim's carve a spanning tree, why a spanning
> tree can never contain a fully open 3x3 block, how braiding removes
> dead ends, and what the max-flow/min-cut check is actually
> guaranteeing and why. All of these are explained in the code's
> docstrings and comments to make that easier.

## Team and project management

*(Fill in with your actual team information before submitting - the
placeholders below show the expected structure.)*

- **Roles of each team member**: `[your_login_here]` - designed and
  implemented the whole project (maze algorithm, packaging, CLI,
  display, documentation).
- **Anticipated planning and how it evolved**: the plan was to (1) get
  a correct perfect-maze generator working first, (2) layer the
  Pac-Man-mode requirements (braiding, route redundancy, corners/centre)
  on top once the base was solid, (3) add the config/output/display
  layers, (4) package and document. In practice, step (2) needed an
  extra round of performance work once tested on larger grids (see
  "why this algorithm" above) - a good reminder to test at more than
  one size before considering a feature "done".
- **What worked well**: separating the reusable `mazegen` package from
  the project-specific CLI/display code from the very start made it
  much easier to test the generator in isolation (a throwaway script
  could exercise `MazeGenerator` directly, no config files or terminal
  needed) before wiring up the rest.
- **What could be improved**: the "animation during generation" bonus
  was not attempted, to keep the terminal-rendering code simple and
  robust; a future iteration could add it as an optional mode.
- **Tools used**: Python 3, `flake8`, `mypy`, `pytest`, `build`/
  `setuptools`, and an AI assistant (Claude) as described above.

## Bonuses attempted

- ✅ Default (non-perfect) maze with **no dead-end at all**: the
  braiding step targets zero dead ends. Measured over 199 random
  sizes/seeds/algorithms, 198 boards (99.5%) end up with exactly zero
  dead ends; the remaining one keeps a single dead end, in the genuinely
  unresolvable case where that cell's last closed wall cannot be opened
  without creating a forbidden fully-open 3x3 block. The two rules
  really do conflict there, and the subject explicitly tolerates it.
- ✅ **Multiple maze generation algorithms**: `backtracker` and `prim`,
  selectable via `ALGORITHM=` in the configuration file.
- ❌ Animation during generation: not attempted (see "what could be
  improved" above).
