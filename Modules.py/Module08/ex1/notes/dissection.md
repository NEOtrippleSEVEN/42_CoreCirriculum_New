# Exercise 1 — Code Dissection & Concept Deep Dive

## 1. `importlib.util.find_spec` — checking without importing

```python
from importlib.util import find_spec

if find_spec(name) is None:
    return None
```

`find_spec("pandas")` runs Python's *import finders* (the same machinery
`import pandas` would use) far enough to locate the module and build a
`ModuleSpec` describing it — but it stops there; it never executes the
module's code. This matters because some packages have expensive or
side-effecting top-level code; checking availability should never risk
triggering that. If no finder can locate the module, it returns `None`
instead of raising, so `is None` is a clean existence check.

## 2. `importlib.metadata.version` — reading installed metadata

```python
from importlib import metadata
return metadata.version(name)
```

Every package installed via pip carries a `*.dist-info` (or `*.egg-info`)
directory alongside it with a `METADATA` file containing its declared
version, author, dependencies, etc. `metadata.version(name)` reads that
file directly — it's the same information `pip show pandas` prints, and
again, no package code runs. Combined with `find_spec`, this gives a
complete "is it there, and what version" check that is both accurate and
side-effect-free.

## 3. Deferred (lazy) imports as a robustness technique

```python
def analyze_matrix_data(rows: int = 1000) -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    ...
```

Normally, `import` statements live at the top of a file. Here they live
*inside* the function body instead. The effect: `import loading` (or
running `python3 loading.py --help`, or just calling
`check_dependencies()`) never touches `pandas`/`matplotlib` at all if
`analyze_matrix_data` is never called — which is exactly the branch that
executes when a required package turns out to be missing. This is what
lets `main()` check dependencies *first*, print instructions and exit
cleanly if something's absent, and only reach the `import pandas`
statement once it is already known to succeed.

## 4. `matplotlib.use("Agg")` before `pyplot`

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
```

Matplotlib picks a rendering **backend** the first time `pyplot` is
imported, and by default tries to find a GUI toolkit (Tk, Qt, ...) to
open an interactive window. In a terminal/CI/server context with no
display, that either fails outright or hangs. `Agg` is a backend that
rasterizes straight to an image buffer/file and needs no display at all
— but the backend must be selected via `matplotlib.use(...)` *before*
`pyplot` is imported, because `pyplot`'s import is what locks the
backend in.

## 5. numpy as the actual data source

```python
def simulate_matrix_data(rows: int) -> "dict[str, object]":
    import numpy as np
    rng = np.random.default_rng(seed=42)
    return {
        "signal": rng.normal(loc=0.0, scale=1.0, size=rows),
        "load_percent": rng.uniform(low=0.0, high=100.0, size=rows),
    }
```

- `np.random.default_rng(seed=42)` creates a **Generator** object — the
  modern numpy random API (`np.random.seed()` + `np.random.rand()` is
  the legacy, process-global-state style; a `Generator` instance keeps
  its own independent state, which is safer once more than one part of
  a program needs randomness).
- `.normal(loc, scale, size)` draws `size` samples from a Gaussian
  distribution centered at `loc` with standard deviation `scale`; each
  call returns a numpy `ndarray`, not a Python list — this is genuinely
  computed, non-hardcoded data, which is exactly what the subject
  requires ("must be the source of your dataset — not hardcoded lists
  or `range()`").
- The fixed `seed=42` is what makes "random" reproducible: the exact
  same 1000 numbers come out on every run, on every machine, which
  matters for anyone verifying the output.

## 6. numpy arrays -> pandas DataFrame

```python
frame = pd.DataFrame(simulate_matrix_data(rows))
```

`pd.DataFrame` accepts a `dict[str, array-like]` and turns each key into
a column, aligning rows by position. Since both `"signal"` and
`"load_percent"` are `ndarray`s of the same length (`rows`), pandas
builds a table with `rows` rows and two columns — no manual loop needed.

## 7. `sys.exit(1)` vs. letting an exception propagate

```python
if missing:
    print_install_instructions(missing)
    sys.exit(1)
```

`sys.exit(1)` raises `SystemExit(1)` internally, which unwinds the
program cleanly (running any pending `finally` blocks) and sets the
process's exit code to `1` — the conventional "something went wrong"
signal a shell script or CI job can check for
(`if ! python3 loading.py; then ...`). This is categorically different
from letting an `ImportError` traceback reach the top: the user gets a
clear, human-readable explanation and the exit status still correctly
reports failure to any automated caller.
