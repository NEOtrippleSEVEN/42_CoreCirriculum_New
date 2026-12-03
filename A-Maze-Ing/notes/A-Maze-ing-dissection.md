# A-Maze-ing — Notes, Dissection & Building Blocks

A study companion to the `A-Maze-ing1/` project. Everything here exists to
let you **explain and defend** the code rather than just run it: the
theory each part rests on, why each design decision was taken, and how the
pieces fit together.

> Kept deliberately outside the project directory so it never ships with
> the graded source or the `mazegen` wheel.

---

## Table of contents

1. [The one-paragraph summary](#1-the-one-paragraph-summary)
2. [Mental model: a maze is a graph](#2-mental-model-a-maze-is-a-graph)
3. [Building block: the 4-bit wall mask](#3-building-block-the-4-bit-wall-mask)
4. [Building block: carving a spanning tree](#4-building-block-carving-a-spanning-tree)
5. [Building block: braiding (dead-end removal)](#5-building-block-braiding-dead-end-removal)
6. [Building block: max-flow, min-cut & Menger](#6-building-block-max-flow-min-cut--mengers-theorem)
7. [Building block: BFS shortest path](#7-building-block-bfs-shortest-path)
8. [Building block: the "42" glyph & flood fill](#8-building-block-the-42-glyph--flood-fill)
9. [Building block: the "no 3×3 open area" rule](#9-building-block-the-no-33-open-area-rule)
10. [File-by-file dissection](#10-file-by-file-dissection)
11. [Execution trace: one full run](#11-execution-trace-one-full-run)
12. [Python & tooling concepts used](#12-python--tooling-concepts-used)
13. [Debug log: bugs found and how](#13-debug-log-bugs-found-and-how)
14. [Defence prep: likely questions](#14-defence-prep-likely-questions)
15. [Glossary](#15-glossary)

---

## 1. The one-paragraph summary

The program reads a `KEY=VALUE` config file, builds a rectangular grid
maze, writes it to disk as one hex digit per cell, and renders it in the
terminal with a small interactive menu. Internally the maze is always
built the same way — **carve a perfect maze first** — and then, in
Pac-Man mode, that perfect maze is *degraded on purpose*: extra walls are
opened to kill dead ends and to guarantee two independent routes from
entry to exit. Every hard requirement is either a graph-theoretic
invariant (connectivity, spanning tree, edge-disjoint paths) or a local
geometric rule (no fully-open 3×3 block).

---

## 2. Mental model: a maze is a graph

This is *the* idea the whole project rests on. Everything else follows.

- Each **cell** `(x, y)` is a **vertex**.
- Each **open wall** between two adjacent cells is an **edge**.
- A **wall** is simply the *absence* of an edge.

Once you accept that, the requirements translate directly:

| Maze requirement | Graph statement |
|---|---|
| Every cell reachable | The graph is **connected** |
| Exactly one route between any two cells | The graph is a **tree** |
| "Perfect maze" | A **spanning tree** of the grid graph |
| A loop / cycle in the maze | A **cycle** in the graph |
| Dead end | A vertex of **degree 1** |
| Two independent routes entry→exit | Two **edge-disjoint paths** |
| Shortest solution | **BFS** on an unweighted graph |

**Key consequence to remember:** a connected graph on `n` vertices is a
tree ⟺ it has exactly `n − 1` edges. That single fact is what
`tests/test_generator_perfect.py` asserts to prove the perfect maze is
genuinely perfect — it counts open edges and compares to `cells − 1`.

Adding *any* edge to a spanning tree creates exactly one cycle. That is
precisely what braiding does, deliberately.

---

## 3. Building block: the 4-bit wall mask

Every cell stores **one integer, 0–15**, where a **set bit means the wall
is closed**:

```
bit 0 (value 1) → North closed
bit 1 (value 2) → East  closed
bit 2 (value 4) → South closed
bit 3 (value 8) → West  closed
```

`0b1111` = 15 = `f` = fully walled cell. `0` = fully open cell.

### Why this encoding

It is chosen so the in-memory representation **is already the output
format**: 0–15 is exactly one hexadecimal digit, so writing the file is a
one-liner with no conversion step:

```python
"".join(format(cell, "x") for cell in row)
```

### Worked example

Read the first cell of a generated `maze.txt`: `9`.

```
9 = 0b1001 = bit0 (North) + bit3 (West)
→ North closed, West closed, East open, South open
```

That is exactly right for the top-left corner: north and west face the
outside border, so they *must* be closed.

### The invariant that matters

A wall is **shared between two cells**, so it is stored twice. Both
copies must always agree. That is why opening a wall always touches both
cells:

```python
def _open_wall(self, x, y, direction, nx, ny):
    self.grid[y][x]   &= ~direction          & 0b1111   # clear my bit
    self.grid[ny][nx] &= ~_OPPOSITE[direction] & 0b1111 # clear their bit
```

`&= ~bit` is the standard "clear a flag" idiom. The `& 0b1111` re-masks
because Python integers are arbitrary-precision and `~1` is `-2`, not
`0b1110`.

`assert_coherent_walls` in `tests/conftest.py` exists purely to police
this invariant — plus the rule that every border-facing wall stays closed.

### Counting open walls (a cell's degree)

```python
def _degree(self, x, y):
    return 4 - bin(self.grid[y][x] & 0b1111).count("1")
```

Count the closed walls via the set bits, subtract from 4. A **dead end**
is `degree == 1`.

---

## 4. Building block: carving a spanning tree

Both algorithms start from a grid with **every wall closed** and open
walls until every cell is reachable exactly once — a spanning tree.

### 4a. Recursive backtracker (default)

A randomized depth-first search:

```
push entry onto the stack, mark it visited
while the stack is not empty:
    look at the cell on top
    if it has unvisited neighbours:
        pick one at random, open the wall between them,
        mark it visited, push it
    else:
        pop (backtrack)
```

**Why it is implemented iteratively with an explicit stack** rather than
with real recursion: a DFS path can be as long as the number of cells. At
300×300 = 90 000 cells that blows Python's default recursion limit
(~1000) instantly. The explicit `stack` list is the same algorithm with
the call stack made manual — a genuinely important point to be able to
explain.

**Texture:** long, winding corridors; few but long dead ends.

### 4b. Randomized Prim's

```
visited = {entry}
frontier = all walls from entry to its neighbours
while frontier:
    pop a random wall from the frontier
    if it leads to an already-visited cell: discard it
    otherwise: open it, mark the new cell visited,
               push that cell's walls onto the frontier
```

**Texture:** short, numerous dead ends, branching spread evenly. It looks
noticeably more "bushy" than the backtracker.

Note it picks a random element from a *list* (`_rng.randrange(len(...))`
then `pop(index)`), not a random *edge weight* — this is the "randomized"
variant, not true Prim's with a priority queue. Worth saying out loud if
asked.

### Why offer two algorithms

Partly the bonus, but structurally it proves a point: everything
downstream (braiding, the "42", the route guarantee, the output format)
depends only on *"a spanning tree exists"*, never on **which** algorithm
produced it. That is good decoupling and is exactly what
`@pytest.mark.parametrize("algorithm", ...)` demonstrates in the tests.

### 4c. The defensive stitch

`_connect_remaining_components()` runs afterwards. Since the "42" cells
are excluded from carving, they could in principle slice the grid into
disconnected regions. This finds any region unreachable from the entry
and opens one wall to reconnect it. With the current glyph it should
never fire — it is a safety net, and it is honest to describe it as one.

---

## 5. Building block: braiding (dead-end removal)

**Braiding** = removing dead ends by opening one extra wall at each one.
Because you are adding edges to a tree, every braid creates a **cycle** —
which is exactly what makes a Pac-Man board fun: you can always run in a
loop instead of getting cornered.

```
repeat until a full pass changes nothing:
    collect every cell with degree == 1
    shuffle them
    for each, try to open one more wall
      (skipping any choice that would create a fully open 3×3 block)
```

Two details worth defending:

- **Why re-collect dead ends each pass:** opening a wall changes a
  neighbour's degree, so one braid can fix (or expose) another. The loop
  runs to a fixed point.
- **Why it can fail:** if *every* remaining closed wall of a dead end
  would create a forbidden 3×3 open block, the cell is stuck. The two
  rules genuinely conflict. Measured: this happens on about **1%** of
  random boards, leaving a single dead end.

---

## 6. Building block: max-flow, min-cut & Menger's theorem

This is the most "academic" part of the project and the most likely thing
to be probed at defence.

### The problem

Removing every dead end is **not enough** to guarantee two independent
routes. Picture two well-connected rooms joined by a single one-cell-wide
corridor. No cell is a dead end, yet that corridor is a single point of
failure: block one wall and entry and exit are severed.

### The theory

**Menger's theorem (edge version):** the maximum number of pairwise
edge-disjoint paths between `a` and `b` equals the minimum number of
edges you must remove to disconnect them.

**Max-flow min-cut theorem:** in a network where every edge has capacity
1, the maximum flow from `a` to `b` equals the size of the minimum cut —
and that value is exactly the number of edge-disjoint paths.

So: **"are there ≥ 2 independent routes?"** becomes **"is the max flow
≥ 2?"** — a question a computer can answer exactly, instead of adding
random loops and hoping.

### The implementation

`_max_flow` runs **Edmonds-Karp**: repeatedly BFS for an augmenting path
in the residual graph and push one unit of flow along it.

It is **capped at 2** (`cap=2`), which is the key efficiency trick — we
never care whether there are 5 routes, only whether there are at least 2.
So it runs **at most two BFS passes**, not a full max-flow computation.

When the flow comes back `< 2`, the set of nodes still reachable from the
source in the residual graph is, by the min-cut theorem, exactly the
**source side of a minimum cut**. Every closed wall leading out of that
set crosses the bottleneck, so opening *any one of them* is guaranteed to
raise the flow. That is `_open_edge_crossing_cut`.

### The performance story (a great thing to tell)

The first version brute-forced it: try a candidate wall, recompute the
whole flow, repeat. Correct, but **~46 seconds on an 80×60 grid**.
Computing the min-cut *once* and then only trying walls that actually
cross it brought it to **~0.1 s** — the same answer, roughly 400× faster,
by using the theory instead of guessing.

**Residual graph, in one line:** pushing flow `u→v` decrements
`capacity[(u,v)]` and *increments* `capacity[(v,u)]`. That reverse edge
is what lets a later path "undo" an earlier bad routing decision — it is
why Edmonds-Karp is correct and not merely greedy.

---

## 7. Building block: BFS shortest path

The maze graph is **unweighted** (every step costs 1), so breadth-first
search finds the shortest path — no need for Dijkstra or A\*. Explain it
as: BFS explores in expanding rings, so the first time you reach the goal
you have necessarily arrived by a shortest route.

The implementation stores a `parent` map of `cell → (previous cell,
direction)`, then walks it backwards from the exit and reverses:

```python
letters = []
node = goal
while node != start:
    previous, direction = parent[node]
    letters.append(_LETTER[direction])
    node = previous
letters.reverse()
```

This is the standard "reconstruct path from parent pointers" pattern.
`solve()` returns the letters (`"NESW"`), `solve_cells()` returns the
coordinates for the display overlay.

`collections.deque` is used because `popleft()` is O(1); a plain list's
`pop(0)` is O(n) and would make BFS quadratic.

---

## 8. Building block: the "42" glyph & flood fill

The digits are 5×7 dot-matrix bitmaps written as strings, where `1` means
"this cell is fully walled off":

```
_DIGIT_FOUR          _DIGIT_TWO
  #...#                .###.
  #...#                #...#
  #...#                ....#
  #####                ...#.
  ....#                ..#..
  ....#                .#...
  ....#                #####
```

Combined with a 1-column gap → an **11×7** glyph, centred with a 2-cell
margin. Too small to fit? Skip it and append a message to `warnings`.

### The two clean-up passes (this is the interesting part)

A hand-drawn glyph can create geometry the rest of the pipeline cannot
repair, so the raw bitmap is post-processed twice — both loops iterate,
because blocking one cell can create a new problem next door:

**1. `_fill_enclosed_holes` — fully enclosed pockets.**
A flood fill from the entry marks every reachable open cell; anything left
over is a pocket the outline sealed off. It could never connect to the
rest of the maze, breaking connectivity outright, so it is folded into
the blocked pattern. (This is why the "4" is drawn open at the top rather
than as a closed triangle.)

**2. `_fill_dead_end_alcoves` — single-entrance alcoves.**
A cell walled in on **three** sides has exactly one possible opening, so
it is a dead end *by construction*. Braiding can never give it a second
exit, and if the entry or exit lands on it, two independent routes become
impossible. Any cell left with ≤ 1 walkable neighbour is folded in too.

The second pass was added during this review — see
[§13](#13-debug-log-bugs-found-and-how). It costs the glyph exactly one
extra pixel (the "2" diagonal becomes one cell thicker) and keeps it
inside its original 11×7 box.

**Flood fill** itself is just DFS/BFS over the grid ignoring walls — the
same traversal used in `_reachable_from`, applied to a different question.

---

## 9. Building block: the "no 3×3 open area" rule

The subject forbids open areas wider than 2 cells. The minimal violation
is a 3×3 block of cells with **no internal walls at all**, so that is
what `_is_block_fully_open` tests.

### A lovely piece of theory

**A perfect maze can never contain a fully open 3×3 block.** Count: 9
cells have 12 internal adjacencies (6 horizontal + 6 vertical). A tree on
9 vertices has exactly 8 edges. 12 > 8, so all-12-open forces a cycle —
impossible in a spanning tree.

**Therefore the check is only ever needed in Pac-Man mode**, where
braiding and the route guarantee are actively *adding* edges. That is why
every wall-opening helper routes through `_creates_large_open_area`.

### The check-then-undo idiom

```python
original_a, original_b = self.grid[y][x], self.grid[ny][nx]
self._open_wall(...)              # speculatively open
try:
    return any(...)               # would it violate the rule?
finally:
    self.grid[y][x]  = original_a # always restore
    self.grid[ny][nx] = original_b
```

The `try/finally` guarantees the grid is restored even if the check
raises. Speculative-mutate-then-restore is cheaper and simpler than
copying the whole grid.

Only the 3×3 windows **containing both changed cells** are re-tested
(`_windows_covering`) — opening one wall cannot affect any other window.
Local invalidation instead of a full rescan.

---

## 10. File-by-file dissection

```
A-Maze-ing1/
├── a_maze_ing.py       CLI entry point — orchestration only
├── config_parser.py    KEY=VALUE → validated Config dataclass
├── output_writer.py    Config + maze → the required file format
├── ascii_display.py    Unicode/ANSI renderer + interactive menu
├── mazegen/            ← THE REUSABLE PACKAGE
│   ├── __init__.py     public surface: MazeGenerator, Direction, errors
│   ├── generator.py    all maze logic (~700 lines)
│   └── pattern.py      the "42" bitmaps + clean-up passes
└── tests/              pytest suite (78 tests)
```

### The architectural split (the point of chapter VI)

`mazegen/` **must not know** that a CLI, a config file, or a terminal
exists. It takes plain arguments, returns plain data. Everything else is
project-specific. That is what makes it genuinely reusable — and it is
also *why the generator was easy to test*: a script can drive
`MazeGenerator` directly with no config file and no terminal.

Dependency direction — note that it only ever points inward:

```
a_maze_ing.py ──┬──> config_parser.py
                ├──> output_writer.py ──> mazegen
                ├──> ascii_display.py ──> mazegen
                └──> mazegen
```

### `mazegen/generator.py` — how the ~700 lines are organised

| Section | Responsibility |
|---|---|
| Constants | `Direction` IntEnum, `_DELTA`, `_OPPOSITE`, `_LETTER` lookups |
| Public API | `generate`, `regenerate`, `solve`, `solve_cells`, `__repr__` |
| Validation | size / coordinate / algorithm checks, raising `MazeGenerationError` |
| Grid helpers | `_blank_grid`, `_open_wall`, `_degree`, `_neighbours` |
| 3×3 rule | `_creates_large_open_area`, `_windows_covering`, `_is_block_fully_open` |
| Spanning tree | `_carve_backtracker`, `_carve_prim`, `_connect_remaining_components` |
| Pac-Man mode | `_braid_dead_ends`, `_ensure_two_routes`, `_ensure_open` |
| Flow | `_build_capacity_graph`, `_max_flow`, `_bfs_augmenting_path` |
| Solving | `_bfs_path` |

`generate()` is the readable spine of the whole project:

```python
self.pattern_cells = pattern_cells_for(...)   # decide the "42" first
self.grid = self._blank_grid()                # everything closed
self._carve_spanning_tree()                   # → a perfect maze
if not self.perfect:                          # Pac-Man extras
    self._braid_dead_ends()                   #   kill dead ends
    self._ensure_two_routes(entry, exit)      #   guarantee redundancy
    self._ensure_open(corners + centre)       #   keep landmarks walkable
```

**Order matters and you should be able to justify it:** the pattern must
exist before carving (those cells are excluded from the tree); braiding
before the route check (braiding may incidentally solve it); the
corner/centre pass last (opening walls can never *undo* connectivity, dead
end removal, or route redundancy — it only ever adds edges).

### `config_parser.py`

Hand-rolled rather than `argparse`/`configparser` because the subject
dictates the exact format. Returns a frozen-ish `@dataclass Config`, so
downstream code gets **typed attributes** (`config.width`) instead of
stringly-typed dict lookups. All failures raise one exception type,
`ConfigError`, which `main()` catches in a single place.

**Validation is layered on purpose**, and the duplication is deliberate:
`config_parser` rejects bad *config files*, `MazeGenerator` rejects bad
*arguments*. The library must defend itself because it will be reused by
callers that never touch this parser.

### `ascii_display.py`

The renderer's clever bit is that it does **not** draw cells — it draws
the `(width+1) × (height+1)` lattice of **corners**, and picks a
box-drawing character for each from a 4-bit mask of which segments meet
there:

```python
_CORNER_CHARS = " ╵╶└╷│┌├╴┘─┴┐┤┬┼"   # indexed by up|right|down|left
```

Mask `0b0011` (up+right) → index 3 → `└`. A 16-entry lookup table
replaces a 16-branch conditional. Same "index a table by a bitmask" trick
as the wall encoding.

ANSI colour is gated behind `sys.stdout.isatty()`, so piping the output to
a file yields clean text instead of escape-code soup.

---

## 11. Execution trace: one full run

`python3 a_maze_ing.py config.txt`

1. `main()` checks argv, calls `parse_config("config.txt")`.
2. `parse_config` → dict → validates → `Config(width=20, height=15, ...)`.
3. `_build_generator(config)` → `MazeGenerator(...)`; `__init__` validates
   again and seeds `random.Random(seed)`.
4. `generator.generate()`:
   - `pattern_cells_for(20, 15, ...)` → 29 blocked cells forming "42"
   - `_blank_grid()` → every cell `0b1111`
   - `_carve_backtracker()` → spanning tree over the 271 non-pattern cells
   - `_braid_dead_ends()` → dead ends → 0
   - `_ensure_two_routes()` → max-flow ≥ 2, else open a cut-crossing wall
   - `_ensure_open(corners + centre)` → each has degree ≥ 2
5. Any `warnings` are printed as `Note: ...`.
6. `write_output_file` → grid rows as hex, blank line, entry, exit,
   `solve()` path.
7. `Seed used: 42` printed so the run is reproducible.
8. `run_interactive_display(generator, on_regenerate=rewrite_output)` —
   renders, reads a menu choice, loops. Choosing **1** regenerates *and*
   rewrites the output file so disk and screen never disagree.

---

## 12. Python & tooling concepts used

| Concept | Where | Why it is there |
|---|---|---|
| `from __future__ import annotations` | every module | lets you write `list[int]`/`X \| None` on Python 3.10 by making annotations lazy strings |
| `IntEnum` | `Direction` | named constants that are *also* usable as raw bitmask ints |
| `Literal["backtracker", "prim"]` | `Algorithm` | the type checker rejects a typo'd algorithm at lint time, not runtime |
| `@dataclass` | `Config` | free `__init__`/`__repr__`/`__eq__` for a pure data holder |
| Type aliases | `Coordinate = tuple[int, int]` | `dict[Coordinate, ...]` reads far better than the raw tuple type |
| Custom exceptions | `ConfigError`, `MazeGenerationError` | callers catch *this project's* failures, not bare `ValueError` |
| `collections.deque` | BFS queues | O(1) `popleft`; a list would make BFS quadratic |
| Set arithmetic | `remaining -= component` | expresses "everything not yet handled" directly |
| `random.Random(seed)` | `self._rng` | a **private** RNG instance → reproducible and immune to other code calling `random.seed()` globally |
| `random.SystemRandom()` | default seed | OS entropy for the initial seed, then a deterministic RNG from there |
| Generator expressions | `sum(1 for ... if ...)` | counting without building an intermediate list |
| `try/finally` | `_creates_large_open_area` | restore state even on an exception |
| Leading underscore | `_helper`, `self._rng` | the convention marking the non-public surface |
| `__all__` | `mazegen/__init__.py` | declares the package's deliberate public API |
| Callback parameter | `on_regenerate` | lets the display notify the CLI without importing it — keeps the dependency one-way |

### Tooling

- **`venv`** — `make install` builds `.venv/` so nothing is installed
  system-wide.
- **`flake8`** — PEP 8 style. The code is reflowed to fit flake8's
  **default 79-column limit**, so it passes with or without a config
  file — an evaluator running a bare `flake8` gets the same clean result.
  `.flake8` therefore sets no `max-line-length`; it exists only for its
  `exclude` list, and *that is not cosmetic:* flake8's built-in
  exclusions do **not** cover `.venv`, so a bare `flake8 .` would
  otherwise walk the entire virtual environment created by `make install`
  and report thousands of errors from third-party code.
- **`mypy`** — static types. Passes with the subject's flags **and** with
  `--strict`, which is a genuinely strong result worth mentioning.
- **`pytest`** — 78 tests. `tests/conftest.py` holds shared invariant
  assertions; `@pytest.mark.parametrize` runs each across both algorithms
  and several seeds.
- **`build` + `pyproject.toml`** — produces the `mazegen` wheel.
  `[tool.setuptools.packages.find] include = ["mazegen*"]` is what keeps
  the project-specific modules **out** of the distributed package.
- **`Makefile`** — `.PHONY` marks targets that are not files; the
  `$(VENV)/bin/activate: requirements.txt` rule means the venv is only
  rebuilt when the requirements actually change.

---

## 13. Debug log: bugs found and how

A record of what was actually wrong — useful both as a defence story and
as a lesson in *how* the bugs surfaced.

### Bug 1 — the "42" alcove: the dead-end bonus failed 100% of the time

**Symptom.** A sweep generating random Pac-Man boards and *counting* dead
ends found that **every** maze large enough to fit the "42" had exactly
one — while the README claimed the bonus succeeded "in the overwhelming
majority of layouts".

**Diagnosis.** Classifying each dead end by its surroundings gave a
strikingly clean signal: **110 out of 110** had exactly three blocked
neighbours. Not random bad luck — structural. Printing the glyph and
scanning it for cells with 3 blocked neighbours found a single culprit:
the pocket at glyph-relative `(col 8, row 5)`, tucked under the diagonal
stroke of the "2".

Walled in on three sides, that cell has exactly **one** possible opening.
`_braid_dead_ends` can never give it a second exit, so it survives every
pass. The existing `_fill_enclosed_holes` did not catch it because the
cell is *not* enclosed — it is reachable, just only one way in.

**Fix.** Generalised the clean-up: `_fill_dead_end_alcoves` folds any cell
with ≤ 1 walkable neighbour into the blocked pattern, iterating since
blocking one cell can create another. Cost: one extra pixel.

**Result.** Dead-end boards went from **100% → 0.5%** (1 of 199 measured,
after the `_ensure_open` fix below also cleared one), and that residual
is the genuine rule conflict described in §5, verified case by case.

**Lesson.** The bug was invisible to eyeballing a rendered maze — one dead
end in a 20×15 board looks like nothing. It only appeared once the test
*counted* the property the requirement actually names. **Assert on the
invariant, not on the vibe.**

### Bug 2 — `tests/test_generator_pacman.py` was a copy-paste duplicate

The file was byte-for-byte identical to `tests/test_config_parser.py`,
docstring included. The suite ran 38 green tests while the mode carrying
**every hard invariant of the subject** had *zero* coverage — which is
precisely why Bug 1 survived. Replaced with real tests (suite: 38 → 78).

**Lesson.** A green suite proves nothing about what it does not assert.
Two files with identical content is a smell worth grepping for.

### Bug 3 — `make lint` did not pass

62 `E501 line too long` errors: the code is written to ~100 columns but no
`.flake8` existed, so flake8 applied its 79-column default. The README
referred to a `.flake8` file that was not in the repository. Added it,
with the `.venv` exclusion described in §12.

### Bug 4 — the output file went stale on regenerate

Choosing **1. Re-generate** built and displayed a new maze but never
rewrote `OUTPUT_FILE`. The file on disk silently disagreed with the screen
for the rest of the session. Fixed with an `on_regenerate` callback so the
display can notify the CLI without importing it.

### Bug 5 — `_ensure_open` did not do what its docstring said

Documented as "make sure every cell has at least two open walls", it
called `_open_one_more_wall` exactly **once** — so a fully closed cell
would end at degree 1, not 2. Unreachable in practice (spanning-tree cells
always start at degree ≥ 1), but the contract and the code disagreed.
Changed to loop until the cell is a real corridor or no wall can legally
be opened.

### Bug 6 — repository hygiene

Six `__pycache__/*.pyc` files were committed and there was no
`.gitignore`. Untracked them and added one.

### Also verified as **correct** (worth knowing you checked)

- `_windows_covering` returns exactly the right 3×3 windows for both
  horizontal and vertical neighbours — checked by hand at the boundaries.
- The residual-graph bookkeeping in `_max_flow` is correct Edmonds-Karp.
- The written solution path never crosses a wall and lands exactly on the
  exit (replayed step by step against the grid).
- Wall coherence, full connectivity and the no-3×3 rule hold across 199
  random boards in both modes and both algorithms.
- 300×300 (the max size) generates in ~2.4 s — no pathological blow-up.
- `mypy --strict` passes on all 14 source files.

---

## 14. Defence prep: likely questions

**"What is a perfect maze?"**
A spanning tree of the grid graph: connected, no cycles, exactly one path
between any two cells, exactly `n − 1` edges for `n` cells.

**"Walk me through the recursive backtracker."**
Randomized DFS: from the current cell pick a random unvisited neighbour,
open the wall, move there; when stuck, backtrack. Implemented iteratively
with an explicit stack because a DFS path can reach 90 000 cells and blow
Python's recursion limit.

**"Why does the backtracker never create a fully open 3×3 block?"**
Because it builds a tree. 9 cells have 12 internal adjacencies; a tree on
9 vertices has 8 edges. Opening all 12 would force a cycle.

**"How do you remove dead ends?"**
Braiding: find every degree-1 cell and open one more wall, skipping any
choice that would create a fully open 3×3 block. Repeat to a fixed point.
Each braid adds an edge to a tree, so each creates exactly one cycle.

**"Why isn't removing dead ends enough for two independent routes?"**
A single-file corridor between two well-connected regions has no dead
ends but is still a single point of failure.

**"So how do you guarantee two routes?"**
Menger's theorem: max edge-disjoint paths = min edge cut. Compute max flow
with unit capacities, capped at 2. If it is below 2, the residual-reachable
set is the source side of a minimum cut, so opening any closed wall
crossing it necessarily increases the flow. Repeat.

**"Why cap the flow at 2?"**
The requirement is "at least two", so we never need the true maximum.
Capping means at most two BFS passes instead of a full max-flow run.

**"Why BFS for the shortest path and not Dijkstra?"**
Every edge costs 1. On an unweighted graph BFS *is* the shortest-path
algorithm, and it is O(V+E) instead of O(E log V).

**"Why is the maze reproducible?"**
All randomness comes from one private `random.Random(seed)` instance.
Same seed + same parameters → same sequence → same maze. If no seed is
given, one is drawn from `SystemRandom` and printed so a run can be
reproduced afterwards.

**"What makes `mazegen` reusable?"**
It has no knowledge of the CLI, the config format, the output format or
the terminal. Plain arguments in, plain data out, packaged as a wheel via
`pyproject.toml` with the project-specific modules deliberately excluded.

**"Where would this break?"**
(1) The 1% of boards where the no-3×3 rule makes a dead end unavoidable.
(2) `MAX_SIZE = 300` is a deliberate guard, not a hard limit — 300×300
takes ~2.4 s and the flow work grows with area. (3) The "42" needs at
least 15×11; below that it is skipped with a warning.

---

## 15. Glossary

| Term | Meaning |
|---|---|
| **Grid graph** | Cells as vertices, adjacency as edges |
| **Spanning tree** | Connected, acyclic subgraph touching every vertex |
| **Perfect maze** | A maze that is a spanning tree — one route between any two cells |
| **Braiding** | Removing dead ends by opening extra walls, creating loops |
| **Dead end** | A cell with exactly one open wall (degree 1) |
| **Degree** | Number of open walls at a cell |
| **Edge-disjoint paths** | Routes sharing no wall — one can be blocked without severing the other |
| **Menger's theorem** | Max edge-disjoint paths = min edge cut |
| **Max-flow min-cut** | Max flow through a network = capacity of its smallest cut |
| **Edmonds-Karp** | Max flow by repeatedly BFS-ing for augmenting paths |
| **Residual graph** | Remaining capacity, including reverse edges that let flow be undone |
| **Augmenting path** | A source→sink path with spare capacity along all its edges |
| **Flood fill** | Traversal marking everything reachable from a start point |
| **BFS** | Breadth-first search; shortest paths on unweighted graphs |
| **Bitmask** | An integer whose individual bits are independent flags |
| **Alcove** | (here) A cell walled in on three sides — an unfixable dead end |
