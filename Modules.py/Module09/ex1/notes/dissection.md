# Exercise 1 — Code Dissection & Concept Deep Dive

## 1. `class ContactType(str, Enum)` — a "string enum"

```python
class ContactType(str, Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"
```

- Plain `Enum` members are *not* strings — `Color.RED == "red"` would be
  `False` for a plain `class Color(Enum): RED = "red"`. Inheriting from
  `str` *as well* makes each member a genuine `str` subclass instance,
  so `ContactType.RADIO == "radio"` is `True`, and `f"{ContactType.RADIO}"`
  or JSON serialization "just works" without extra conversion code.
- Pydantic recognizes `Enum` subclasses specially: a field typed
  `ContactType` accepts either an actual `ContactType` member or any raw
  value matching one of the members (here, `"radio"`, `"visual"`, etc.)
  — anything else (`"morse_code"`) fails validation with a clear "input
  should be 'radio', 'visual', 'physical' or 'telepathic'" message,
  generated automatically from the enum's own members.

## 2. `@model_validator(mode="after")` — timing matters

```python
@model_validator(mode="after")
def check_business_rules(self) -> "AlienContact":
    ...
    return self
```

Pydantic v2 offers two validator modes:

- `mode="before"`: runs on the *raw input* (often a `dict`), before any
  field has been parsed/coerced — useful for restructuring input data,
  but you can't rely on fields being the right type yet.
- `mode="after"`: runs on `self`, the model instance, *after* every
  field has already passed its own validation and been coerced to its
  final type — this is what lets `check_business_rules` safely compare
  `self.contact_type` (already a `ContactType`) against
  `self.witness_count` (already a validated `int`) without re-checking
  their basic shape.

The method is bound (`self` is the first parameter, like any instance
method) and **must return the instance** — `mode="after"` validators are
allowed to return a *modified* `self` (e.g. after normalizing a field),
so Pydantic always uses whatever the validator returns as the final
result, not whatever `self` looked like beforehand.

## 3. `raise ValueError(...)` inside a validator, specifically

```python
if not self.contact_id.startswith("AC"):
    raise ValueError("Contact ID must start with 'AC'")
```

Pydantic validators are expected to signal failure by raising
`ValueError` or `AssertionError` — Pydantic catches exactly these two
exception types around every validator call and folds them into the
model's `ValidationError`, alongside per-field errors, as one unified
error report. Raising anything else (say, a custom `AlienContactError`)
would **not** be caught by Pydantic's validation machinery — it would
propagate straight out of `AlienContact(...)`, crashing the program
instead of producing a structured validation failure. This is why the
exercise's own tip explicitly says to use `ValueError`.

## 4. Why the message says "Value error, ..." internally

```python
message = error.errors()[0]["msg"]
prefix = "Value error, "
if message.startswith(prefix):
    message = message[len(prefix):]
```

When Pydantic catches a `ValueError` raised from inside a custom
validator, it wraps it into an error entry whose `type` is
`"value_error"` and whose `msg` is `"Value error, " + str(original
exception)` — the prefix exists so that, when *several* kinds of errors
are mixed together in one `ValidationError` (some from built-in
constraints like `le`, some from custom `ValueError`s), you can tell at
a glance which category each one came from. Stripping the prefix here
is purely cosmetic, to make the demo's printed output read as a single,
clean sentence.

## 5. Four independent `if` checks, one `raise` each

The validator checks contact-ID prefix, then physical-contact
verification, then telepathic witness count, then strong-signal message
presence — in that order, each with its own early `raise ValueError`.
Because `raise` immediately exits the function, **only the first
violated rule** in this particular validator is ever reported (unlike
ex0, where multiple *field-level* errors can all show up in
`.errors()` at once). If you wanted every business-rule violation
reported simultaneously, you'd collect messages into a list and raise
one combined `ValueError` at the end instead of raising immediately —
a legitimate design choice either way, depending on whether "tell me
everything wrong" or "tell me the first thing to fix" fits the use case
better.
