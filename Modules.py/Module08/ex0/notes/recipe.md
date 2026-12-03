# Exercise 0 — Entering the Matrix: Build Recipe

## Goal

Write a program that can tell, from *inside itself*, whether it is
currently running inside a Python **virtual environment** — and explain
what that means and how to get into one if it isn't.

## Ingredients

| Piece | Role |
|---|---|
| `sys.prefix` / `sys.base_prefix` | Where the *active* interpreter looks for packages vs. where the *original* system interpreter lives. |
| `sys.executable` | Absolute path to the Python binary currently running the script. |
| `os.environ.get("VIRTUAL_ENV")` | Set by the `activate` script to the venv's directory — a second, corroborating signal. |
| `site.getsitepackages()` | Where `pip install` actually drops packages for this interpreter. |

## Step-by-step recipe

1. **Detect the environment** (`in_virtual_env`): compare
   `sys.prefix` (where *this* interpreter looks for packages) to
   `sys.base_prefix` (where the *original*, system-wide Python install
   lives). Outside a venv these are the same path; a venv's `pyvenv.cfg`
   makes `sys.prefix` point at the venv directory while
   `sys.base_prefix` still points at the system Python that created it.
   A simple `!=` is therefore a reliable, dependency-free detector.

2. **Name the environment** (`env_name`): prefer the
   `VIRTUAL_ENV` environment variable if the `activate` script set it
   (it holds the venv's full path); otherwise fall back to the last
   path segment of `sys.prefix`. Two signals instead of one make the
   report correct even if a venv was entered in an unusual way (e.g. by
   directly invoking `matrix_env/bin/python3` without sourcing
   `activate`).

3. **Locate where packages install** (`site_packages_paths`):
   `site.getsitepackages()` returns exactly that, but it can raise
   `AttributeError` in a small number of Python builds/virtualenv
   implementations, so a manual fallback recomputes the conventional
   path from `sys.prefix` and the running Python's version.

4. **Branch the whole report on step 1's answer**: `print_inside_construct`
   and `print_outside_matrix` are two completely separate, verbose
   report functions — not one function with `if` statements sprinkled
   through it — because the two states genuinely have different
   information to show (a warning + install instructions vs. a success
   report + package path).

5. **Test both branches for real**: run the script as-is (outside any
   venv) to see the warning path, then:
   ```bash
   python3 -m venv matrix_env
   source matrix_env/bin/activate
   python3 construct.py   # now the success path
   ```

## Why not just check `sys.executable`'s path for "venv" in it?

That would be fragile (it depends entirely on someone naming their venv
folder something recognizable) and wouldn't work for `virtualenv`-style
tools, Conda environments, or a venv named anything else. Comparing
`sys.prefix` to `sys.base_prefix` is how `venv`/`virtualenv` themselves
signal "I am active" — it's the mechanism, not a naming convention.
