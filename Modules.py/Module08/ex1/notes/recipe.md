# Exercise 1 — Loading Programs: Build Recipe

## Goal

Build a small data pipeline (numpy generates data -> pandas structures
it -> matplotlib visualizes it) that never crashes just because a
dependency isn't installed, and that documents *both* ways of declaring
those dependencies: `pip` (`requirements.txt`) and `Poetry`
(`pyproject.toml`).

## Ingredients

| Piece | Role |
|---|---|
| `requirements.txt` | The pip-style dependency list: flat, unlocked. |
| `pyproject.toml` | The Poetry-style dependency spec: declares *ranges*, Poetry itself resolves and locks exact versions into `poetry.lock` (not required here, but that's what `poetry install` would generate). |
| `importlib.util.find_spec` / `importlib.metadata` | Standard-library tools to check "is this installed?" and "which version?" *without* importing the package. |
| `simulate_matrix_data` | numpy is the actual source of the dataset — `np.random.default_rng(...)`, never a hardcoded list. |
| `analyze_matrix_data` | pandas turns the numpy arrays into a `DataFrame`; matplotlib renders and saves a plot. |

## Step-by-step recipe

1. **Check dependencies without importing them for real**
   (`package_version`): `importlib.util.find_spec(name)` asks Python's
   import machinery "could I import this?" without actually running the
   package's code. If it returns `None`, the package isn't installed.
   `importlib.metadata.version(name)` then reads the installed
   package's metadata (the same data `pip show <name>` reads) to get its
   version string — again, without importing the package's Python code.

2. **Report status per package** (`print_dependency_report`): loop over
   a fixed list of required + optional packages, printing `[OK] name
   (version) - description` or `[MISSING] name - not installed`. This
   list-driven design means adding a new dependency later is a one-line
   change to `REQUIRED_PACKAGES`, not a new `if` branch.

3. **Fail soft, not hard, when something required is missing**
   (`missing_required` + `print_install_instructions`): if any required
   package is absent, print *both* the pip and the Poetry installation
   commands and exit with a non-zero status (`sys.exit(1)`) — never let
   a bare `ImportError` traceback reach the user.

4. **Generate the dataset from numpy, not from a literal list**
   (`simulate_matrix_data`): `np.random.default_rng(seed=42)` creates a
   seeded random generator (reproducible runs), then `.normal(...)` and
   `.uniform(...)` produce the actual arrays. The `seed` is what makes
   "random" data still reproducible for grading/testing — same seed,
   same numbers, every run.

5. **Hand the arrays to pandas** (`analyze_matrix_data`):
   `pd.DataFrame(simulate_matrix_data(rows))` — a `dict[str, ndarray]`
   becomes a DataFrame with one column per key. This is the natural
   numpy → pandas hand-off: numpy is for raw numeric computation, pandas
   is for labeled, tabular manipulation on top of it.

6. **Visualize with matplotlib, headless**: `matplotlib.use("Agg")` is
   set *before* `import matplotlib.pyplot as plt` — `Agg` is a
   non-interactive backend that renders straight to a file instead of
   trying (and failing) to open a GUI window, which matters because
   this script may run in a terminal/CI environment with no display.

7. **Import the heavy libraries lazily, inside the functions that need
   them** (not at module top level): this means the module can be
   imported, and `check_dependencies()`/`print_install_instructions()`
   can run, even when `pandas`/`matplotlib` aren't installed at all —
   the program only touches them once it has already confirmed they
   exist.

8. **Write both dependency files**:
   - `requirements.txt`: one `package>=version` per line — what
     `pip install -r requirements.txt` reads.
   - `pyproject.toml`: a `[tool.poetry.dependencies]` table with
     caret-range versions (`^2.1.0` means "compatible with 2.1.0, allow
     up to but not including 3.0.0") — what `poetry install` reads to
     resolve and lock the full dependency tree.

## pip vs. Poetry, in one sentence each

- **pip + requirements.txt**: installs exactly the versions the file
  allows, right now, with no record of what was *actually* resolved for
  transitive dependencies — re-running the install later can silently
  pull in newer transitive versions.
- **Poetry + pyproject.toml**: resolves the *entire* dependency graph
  once and writes the exact result to `poetry.lock`; every subsequent
  `poetry install` reproduces those exact versions, on any machine,
  until someone deliberately updates the lock file.
