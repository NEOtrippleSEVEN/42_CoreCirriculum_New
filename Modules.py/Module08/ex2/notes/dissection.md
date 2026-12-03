# Exercise 2 — Code Dissection & Concept Deep Dive

## 1. Why `.env` files exist, and what `load_dotenv()` actually does

A `.env` file is just plain text, `KEY=value` per line — it is **not**
magically read by the OS or by Python; nothing about it is special
except convention. `python-dotenv`'s `load_dotenv()` is what gives it
meaning: it opens the file, parses each `KEY=value` line, and calls the
equivalent of `os.environ.setdefault(key, value)` for each one.

The crucial word is **setdefault**: if `MATRIX_MODE` is *already* present
in `os.environ` (because it was exported in the shell, or passed inline
like `MATRIX_MODE=production python3 oracle.py`), `load_dotenv()` leaves
it alone. Only variables *not already set* get filled in from the file.
This single behavior is the entire mechanism behind "environment
variables override the `.env` file" — there is no special-case code for
it anywhere in `oracle.py`; it falls straight out of calling
`load_dotenv()` before reading anything.

## 2. `os.environ.get(name, default)` vs. `os.environ[name]`

```python
mode = os.environ.get("MATRIX_MODE", "development")
```

`os.environ` behaves like a `dict[str, str]`. Indexing it with `[]`
raises `KeyError` if the key is absent — appropriate when a missing
variable should be a hard error. `.get(name, default)` instead returns
`default` when the key is missing, and the actual value when it is
present. Every setting in `load_config()` uses `.get`, because "unset"
is a normal, expected state this program must handle gracefully, not an
exceptional one — except in production, where `validate_config`
explicitly re-introduces that "this should be an error" check, on
purpose, for exactly two settings.

## 3. `@dataclass` instead of five loose variables

```python
@dataclass
class OracleConfig:
    mode: str
    database_url: Optional[str]
    api_key: Optional[str]
    log_level: str
    zion_endpoint: Optional[str]
```

`@dataclass` auto-generates `__init__`, `__repr__`, and `__eq__` from the
annotated fields — so `OracleConfig(mode=..., database_url=..., ...)`
just works, without writing an `__init__` by hand. Bundling five related
values into one typed object (rather than five separate function
parameters threaded through every helper) means every function that
needs "the config" takes exactly one argument, and mypy can check that
every field access (`config.mode`, `config.api_key`, ...) is spelled
correctly and used with the right type.

## 4. `Optional[str]` fields and what they communicate

`database_url: Optional[str]` documents, in the type itself, that "no
database configured" is a legitimate value this field can hold (`None`),
not just an accident. Every function that reads `config.database_url`
(`describe_database`, `validate_config`) has to account for the `None`
case — `if not config.database_url:` — and mypy will flag it if a
future change forgets to.

## 5. Mode-dependent defaults

```python
mode = os.environ.get("MATRIX_MODE", "development")
default_log_level = "DEBUG" if mode == "development" else "WARNING"
```

Note the order: `mode` is resolved *first*, then used to pick
`default_log_level`. This is a small but important pattern — one piece
of configuration (`mode`) is allowed to influence the *default* of
another (`log_level`) before the user's actual `LOG_LEVEL` value (if
any) is read via `.get("LOG_LEVEL", default_log_level)`. The end result:
explicit `LOG_LEVEL` always wins; absent that, the default itself is
already mode-aware.

## 6. Raising a specific exception, with a message that names names

```python
missing = [
    name for name, value in (
        ("DATABASE_URL", config.database_url),
        ("API_KEY", config.api_key),
    )
    if not value
]
if missing:
    raise OracleConfigError(
        "Missing required production configuration: " + ", ".join(missing)
    )
```

Iterating over a tuple of `(name, value)` pairs, rather than writing two
near-identical `if not config.database_url: ...` / `if not
config.api_key: ...` blocks, means adding a third required-in-production
setting later is a one-line change to the tuple, not a copy-pasted
`if`. The resulting message lists every missing variable at once
(`"Missing required production configuration: DATABASE_URL, API_KEY"`)
instead of forcing the user to fix one, rerun, discover the next one is
also missing, and repeat.

## 7. Never printing the secret itself

```python
def describe_api(config: OracleConfig) -> str:
    return "Authenticated" if config.api_key else "Missing API key"
```

`describe_api` never returns `config.api_key` — only a boolean-derived
message. This matters beyond style: terminal output often ends up in
shell history, CI logs, or screen recordings. A "configuration report"
tool that itself leaks the value of `API_KEY` would defeat the purpose
of having a secret in the first place.

## 8. `sys.exit(1)` from inside a `try/except`

```python
try:
    validate_config(config)
except OracleConfigError as error:
    print(f"CRITICAL: {error}")
    sys.exit(1)
```

Catching the *specific* `OracleConfigError` (not a bare `except:` or
`except Exception:`) means a genuine bug elsewhere in the program (say,
an unrelated `TypeError`) is *not* silently swallowed and reported as a
"missing configuration" problem — it still propagates and shows a real
traceback, which is what you want for anything that isn't the one,
well-understood failure mode this `except` clause exists to handle.
