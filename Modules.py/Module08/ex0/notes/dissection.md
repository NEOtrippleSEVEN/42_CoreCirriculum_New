# Exercise 0 — Code Dissection & Concept Deep Dive

## 1. What a virtual environment actually *is*

A venv is not a different Python binary — `matrix_env/bin/python3` is
usually a symlink (or tiny shim) pointing back at the system Python that
created it. What actually changes is **where that interpreter looks for
importable packages**. When you run `python -m venv matrix_env`, Python
writes a `pyvenv.cfg` file into `matrix_env/` and, at interpreter
startup, `site.py` reads that file to decide `sys.prefix`. This is the
entire mechanism — no magic, no process isolation, just "which
directory does `import` search."

## 2. `sys.prefix` vs. `sys.base_prefix`

```python
def in_virtual_env() -> bool:
    return sys.prefix != sys.base_prefix
```

- `sys.base_prefix`: the installation prefix of the Python that was
  *originally installed* (e.g. `/opt/pyenv/versions/3.13.1`). This never
  changes, venv or not.
- `sys.prefix`: the installation prefix the *running* interpreter
  currently uses to resolve the standard library and, more importantly,
  `site-packages`. Outside a venv, this equals `sys.base_prefix`. Inside
  one, it is rewritten to the venv's own directory
  (e.g. `/tmp/matrix_env`).

Because `pip install` always installs into whatever `sys.prefix` points
at, comparing the two tells you, unambiguously, "am I isolated from the
system installation right now?"

## 3. Why check `os.environ.get("VIRTUAL_ENV")` too

```python
virtual_env = os.environ.get("VIRTUAL_ENV")
if virtual_env:
    return os.path.basename(virtual_env.rstrip(os.sep))
```

`sys.prefix` tells you *that* you're isolated and *where* — but its
value is an absolute path like `/tmp/matrix_env`, and taking just the
last path component (`os.path.basename`) already gives a readable name.
The `VIRTUAL_ENV` env var is a second, independent source for the same
information, set by the shell's `activate` script rather than computed
by the interpreter itself — using it when present is slightly more
faithful to "what did the user actually name/activate," and falling
back to `sys.prefix` keeps the function correct even if `python3` was
invoked directly from the venv's `bin/` folder without `source
activate` ever running (which never sets `VIRTUAL_ENV`).

## 4. `os.path.basename` and `rstrip(os.sep)`

```python
os.path.basename(virtual_env.rstrip(os.sep))
```

`os.path.basename("/tmp/matrix_env")` → `"matrix_env"` — it returns the
final path component. The `.rstrip(os.sep)` guards against a trailing
slash (`"/tmp/matrix_env/"`), which would otherwise make `basename`
return an empty string (the "last component" of a path ending in `/` is
nothing). `os.sep` is used instead of a hardcoded `"/"` so the same code
is correct on Windows (`os.sep == "\\"`) as well as POSIX.

## 5. `site.getsitepackages()` and its fallback

```python
def site_packages_paths() -> list[str]:
    try:
        return site.getsitepackages()
    except AttributeError:
        ...
        version = f"python{sys.version_info.major}.{sys.version_info.minor}"
        return [os.path.join(sys.prefix, "lib", version, "site-packages")]
```

- `site.getsitepackages()` asks the standard library's own `site` module
  — the same module responsible for actually configuring import paths at
  interpreter startup — where it would install packages for the current
  `sys.prefix`. Using the authoritative source beats guessing a path.
- The function is wrapped in `try/except AttributeError` because some
  environments (particularly certain `virtualenv`-created, as opposed to
  stdlib `venv`-created, environments in older Python versions) simply
  don't define `getsitepackages` on `site`. The fallback rebuilds the
  conventional POSIX/Windows site-packages layout by hand from
  `sys.prefix` and `sys.version_info`, so the program degrades
  gracefully instead of crashing.
- `sys.version_info.major` / `.minor` are integers (`3`, `13`), and the
  f-string formats them into the `pythonX.Y` directory-naming convention
  every CPython build uses under `lib/`.

## 6. Two fully separate report functions, not one branchy one

`print_outside_matrix()` and `print_inside_construct()` share almost no
lines. Deliberately: trying to unify them into a single function with an
`if inside: ... else: ...` sprinkled through a dozen `print()` calls
would make each branch harder to read in isolation, for no real benefit
— they don't actually share much logic, only the *shape* of "print a
status line, then details, then a follow-up." Keeping them separate
means each function reads top-to-bottom as exactly what gets printed for
that one scenario.
