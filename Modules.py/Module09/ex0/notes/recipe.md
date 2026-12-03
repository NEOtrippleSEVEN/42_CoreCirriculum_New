# Exercise 0 — Space Station Data: Build Recipe

## Goal

Learn the smallest possible unit of Pydantic: a `BaseModel` subclass
whose fields are declared once, validated automatically on every
construction, and rejected with a clear error the moment a rule is
broken.

## Ingredients

| Piece | Role |
|---|---|
| `pydantic.BaseModel` | Base class that turns type-annotated class attributes into validated fields. |
| `pydantic.Field(...)` | Attaches extra constraints (`min_length`, `max_length`, `ge`, `le`, `default`) to a field beyond what its plain type says. |
| `pydantic.ValidationError` | The exception every failed validation raises — carries a structured list of every individual problem, not just one string. |

## Step-by-step recipe

1. **Declare the model** (`SpaceStation(BaseModel)`): each attribute is a
   type annotation, exactly like a `dataclass`. Pydantic reads these
   annotations at class-creation time and builds a validator for each
   one.

2. **Attach range/length constraints with `Field(...)`**:
   `crew_size: int = Field(ge=1, le=20)` means "must be an `int`, and
   also `>= 1` and `<= 20`." `station_id: str = Field(min_length=3,
   max_length=10)` does the string-length equivalent. The type
   annotation (`int`, `str`, `float`) handles *kind*; `Field(...)`
   handles *range*.

3. **Give a field a default** so it's optional at construction time:
   `is_operational: bool = True` — any `SpaceStation(...)` call that
   omits `is_operational` gets `True` automatically.

4. **Make a field genuinely optional** with `Optional[str]` *and* a
   `Field(default=None, ...)`: `notes` can be entirely absent, not just
   defaulted to an empty string — `None` and `""` mean different things
   ("no notes were ever written" vs. "notes were written and are
   empty").

5. **Let Pydantic coerce compatible types**: `last_maintenance` is typed
   `datetime`, but the demo constructs it with a plain ISO-format
   string, `"2024-01-15T10:00:00"`. Pydantic parses that string into a
   real `datetime` object during validation — this conversion is a
   headline Pydantic feature, not a hack.

6. **Trigger, catch, and report a validation failure**: building a
   second `SpaceStation` with `crew_size=25` raises
   `ValidationError` because `25 > 20` violates the `le=20` constraint.
   Catching it and reading `.errors()[0]["msg"]` extracts a plain,
   human-readable sentence describing exactly what went wrong.

## Why not just write `if` checks by hand?

You'd end up re-deriving, by hand, everything Pydantic already gives you
for free: type coercion (`str` → `datetime`), a structured list of
*every* violated rule (not just the first one your `if` chain happened
to check), and a consistent, readable error message format. The
declarative version (`Field(ge=1, le=20)`) is also self-documenting —
the constraint lives right next to the field it applies to, instead of
in a separate validation function that has to be kept in sync by hand.
