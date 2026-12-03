# Exercise 1 — Alien Contact Logs: Build Recipe

## Goal

Go beyond per-field constraints (ex0) to rules that only make sense once
you know *several* fields at once — "telepathic contact needs 3+
witnesses" can't be expressed on the `witness_count` field alone,
because it depends on `contact_type` too. This is what
`@model_validator(mode="after")` is for.

## Ingredients

| Piece | Role |
|---|---|
| `ContactType(str, Enum)` | A closed set of allowed strings (`"radio"`, `"visual"`, `"physical"`, `"telepathic"`) — Pydantic rejects anything outside this set automatically. |
| `AlienContact(BaseModel)` | Per-field constraints, exactly like ex0. |
| `@model_validator(mode="after")` | Runs *after* every individual field already validated — free to compare fields against each other. |

## Step-by-step recipe

1. **Define a closed vocabulary with `Enum`**: `class ContactType(str,
   Enum): RADIO = "radio"; ...`. Inheriting from both `str` and `Enum`
   (a "string enum") means each member behaves as a real string at
   runtime (`ContactType.RADIO == "radio"` is `True`) while still being
   a first-class enum for pattern-matching and `is` comparisons — and
   critically, Pydantic accepts either the enum member *or* the raw
   string `"radio"` as input, validating that it's one of the four
   allowed values either way.

2. **Declare the per-field rules**, same recipe as ex0:
   `contact_id: str = Field(min_length=5, max_length=15)`,
   `signal_strength: float = Field(ge=0.0, le=10.0)`, and so on.

3. **Add the cross-field rules with a `model_validator`**:

   ```python
   @model_validator(mode="after")
   def check_business_rules(self) -> "AlienContact":
       if not self.contact_id.startswith("AC"):
           raise ValueError("Contact ID must start with 'AC'")
       ...
       return self
   ```

   `mode="after"` means this method runs once every individual field
   has *already* passed its own validation — so inside the method,
   `self.contact_type` is guaranteed to already be a real `ContactType`
   member, `self.witness_count` a real `int` in range, etc. The method
   is free to compare them to each other.

4. **Raise `ValueError` (not a custom exception) for a business-rule
   failure**: Pydantic specifically watches for `ValueError` (and
   `AssertionError`) raised inside a validator and wraps it into the
   model's overall `ValidationError`, alongside any field-level errors.
   Any *other* exception type would propagate as a raw crash instead of
   a clean validation failure.

5. **Always `return self` at the end**: the "after" validator is
   allowed to *mutate* `self` (e.g. normalize a field) before returning
   it — the returned object is what becomes the final, validated model
   instance. Forgetting the `return self` is a classic mistake the
   subject's own tip calls out.

## Why four separate rules in one method, instead of four `@field_validator`s?

Each rule genuinely needs *more than one field* to evaluate (contact
type + witness count; contact type + is_verified; signal strength +
message). A `@field_validator` only ever sees the one field it's
attached to, so none of these four rules could be expressed that way —
`model_validator(mode="after")`, which sees the whole, already-validated
model, is the correct tool.
