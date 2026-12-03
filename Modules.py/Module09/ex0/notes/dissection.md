# Exercise 0 — Code Dissection & Concept Deep Dive

## 1. How `BaseModel` turns annotations into validation

```python
class SpaceStation(BaseModel):
    station_id: str = Field(min_length=3, max_length=10)
    crew_size: int = Field(ge=1, le=20)
```

Pydantic uses a **metaclass** behind `BaseModel` that inspects the
class body at *class-creation* time (i.e. once, when Python first reads
`class SpaceStation(BaseModel): ...`), collects every annotated
attribute into an internal schema, and compiles a fast validator for it
(Pydantic v2's validation core is written in Rust, via the `pydantic-core`
package, for speed). None of this happens per-instance — the expensive
"figure out how to validate this shape" work happens once; every
`SpaceStation(...)` call afterward just runs the pre-built validator.

## 2. `Field(...)` vs. a bare default value

```python
crew_size: int = Field(ge=1, le=20)      # constraint, no default
is_operational: bool = True              # plain default, no constraint
notes: Optional[str] = Field(default=None, max_length=200)  # both
```

`= True` alone means "this is the default value if omitted, no extra
rules." `Field(...)` is how you add rules (`ge`, `le`, `min_length`,
`max_length`, and more) — and if you also want a default *and* a rule,
the default moves inside `Field(default=..., ...)` rather than sitting
after `=` directly, since `Field(...)` itself is what ends up assigned
to the class attribute.

## 3. Automatic type coercion: strings into `datetime`

```python
last_maintenance: datetime
...
SpaceStation(..., last_maintenance="2024-01-15T10:00:00")
```

The type annotation says `datetime`, but the value passed in is a
`str`. Pydantic does not treat this as a type error — during
validation, it tries to *parse* the input into the annotated type.
`datetime` fields accept ISO-8601 strings (among a few other common
formats) and get converted automatically; after construction,
`station.last_maintenance` is a genuine `datetime` object, not a
string, so `.year`, `.strftime(...)`, etc. all work immediately. This
is what the subject's "Pro Tip" refers to, and it is one of Pydantic's
main selling points over hand-rolled validation: the *boundary*
(strings in, from JSON/forms/CLI args) doesn't have to match the
*internal* representation you actually want to work with.

## 4. `ValidationError` is a collection, not a single message

```python
try:
    SpaceStation(..., crew_size=25, ...)
except ValidationError as error:
    print(error.errors()[0]["msg"])
```

- `error.errors()` returns a **list** of dictionaries, one per violated
  rule — if three fields were invalid simultaneously, `.errors()` would
  have three entries, each with its own `loc` (which field), `msg`
  (human-readable description), `type` (a machine-readable error code),
  and `input` (what was actually passed in).
- This example only reads `.errors()[0]["msg"]` because only one
  constraint was broken, but the *design* — returning everything wrong
  at once, rather than stopping at the first problem — is what makes
  Pydantic practical for validating, say, a form submission: the user
  can be told about every mistake in one pass instead of one at a time.
- The exact wording `"Input should be less than or equal to 20"` is
  Pydantic's built-in message for a violated `le` constraint — it is
  generated automatically from the constraint definition, not written
  by hand anywhere in this file.

## 5. Why the demo function is called `main()` and guarded

```python
if __name__ == "__main__":
    main()
```

This is the standard Python idiom for "run this code only when the
file is executed directly (`python3 space_station.py`), not when it's
imported as a module elsewhere" (`__name__` is set to `"__main__"` only
in the former case). It keeps `SpaceStation` importable and reusable
from other files/tests without side effects, while still letting the
file double as a runnable demonstration script.
