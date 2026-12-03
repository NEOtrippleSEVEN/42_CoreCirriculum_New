# Exercise 2 — Accessing the Mainframe: Build Recipe

## Goal

Configure a program the way real services are configured: never hardcode
secrets, read settings from environment variables, use a local `.env`
file for development convenience, and make sure real environment
variables always win over the file. Behave differently — and visibly —
depending on `MATRIX_MODE`.

## Ingredients

| Piece | Role |
|---|---|
| `python-dotenv`'s `load_dotenv()` | Reads a `.env` file (if present) and copies its `KEY=value` lines into `os.environ`, **without overwriting** keys that are already set. |
| `os.environ.get(name, default)` | The actual read of each setting, always going through the process environment — never a literal string. |
| `OracleConfig` (`@dataclass`) | A typed bundle of the five settings, instead of passing five loose variables around. |
| `OracleConfigError` | Dedicated exception for "production is missing something it needs." |
| `.env.example` | A **committed** template showing which keys exist, with obviously-fake placeholder values. |
| `.env` | The **real**, per-developer file — never committed (see `.gitignore`). |

## Step-by-step recipe

1. **Load `.env` first, at the very top of `main()`**: `load_dotenv()`
   looks for a `.env` file in the current directory (or a parent), reads
   it, and calls `os.environ.setdefault(key, value)` for each line —
   `setdefault` is the mechanism behind "don't override what's already
   set," which is exactly the priority order the subject asks for
   (real env vars > `.env` file).

2. **Read every setting through `os.environ.get`** (`load_config`):
   never `os.environ["API_KEY"]` (which raises `KeyError` on a typo or a
   genuinely-missing var) — always `.get(name, default_or_None)`, so a
   missing variable becomes a value the rest of the program can check
   for (`None`), not a crash.

3. **Pick sensible defaults that depend on `mode`**: the default
   `LOG_LEVEL` is `"DEBUG"` in development but `"WARNING"` in
   production — configuration defaults are allowed to be
   mode-dependent, since "verbose logging by default" is a
   *development* convenience, not something you want silently defaulted
   on in production.

4. **Enforce stricter rules only in production** (`validate_config`):
   development mode never raises — missing settings just show up as
   `"Not configured"` / `"Missing API key"` in the report. Production
   mode actively checks that `DATABASE_URL` and `API_KEY` are present
   and raises `OracleConfigError`, listing exactly what's missing, if
   not. This is "different configuration for development/production"
   made concrete and testable, not just a comment.

5. **Turn the exception into a clean exit, not a traceback**
   (`main`): `try: validate_config(config) except OracleConfigError as
   error: print(...); sys.exit(1)`.

6. **Report what was loaded, never the raw secret values themselves**
   (`print_configuration`): the report shows *whether* the API key is
   present (`"Authenticated"` / `"Missing API key"`), never the key's
   actual value — printing secrets to a log or terminal is itself a
   security mistake, even in a "just checking config" tool.

7. **Ship the discipline as files, not just code**: `.env.example`
   documents every variable name with a harmless placeholder value and
   *is* committed; `.gitignore` lists `.env` so the real file — and any
   real secret it holds — can never accidentally be committed;
   `requirements.txt` pins `python-dotenv`.

## Testing the priority rule yourself

```bash
cp .env.example .env          # now .env sets MATRIX_MODE=development
python3 oracle.py             # reads development settings from .env

MATRIX_MODE=production python3 oracle.py
# the real environment variable wins: Mode: production
# (other settings not overridden on the command line still come from .env)
```
