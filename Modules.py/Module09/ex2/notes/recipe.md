# Exercise 2 — Space Crew Management: Build Recipe

## Goal

Model a real relationship: a `SpaceMission` *has many* `CrewMember`s.
Nest one Pydantic model inside another, validate a list of them, and
write mission-wide rules that read the whole crew list at once (a
majority-experience rule, an at-least-one-leader rule).

## Ingredients

| Piece | Role |
|---|---|
| `Rank(str, Enum)` | Closed set of crew ranks, same pattern as ex1's `ContactType`. |
| `CrewMember(BaseModel)` | The "child" model — validated completely on its own. |
| `SpaceMission(BaseModel)` | The "parent" model, whose `crew` field is `list[CrewMember]`. |
| `@model_validator(mode="after")` | Mission-wide safety rules that read `self.crew` as a whole. |

## Step-by-step recipe

1. **Define the child model first** (`CrewMember`): exactly the ex0/ex1
   recipe — per-field constraints, an enum for `rank`, a default for
   `is_active`. It knows nothing about missions; it validates itself in
   complete isolation.

2. **Nest it inside the parent** (`SpaceMission.crew`):
   `crew: list[CrewMember] = Field(min_length=1, max_length=12)`. This
   single line does three things at once: (a) declares the field as a
   Python `list`, (b) tells Pydantic every element of that list must
   itself validate as a `CrewMember`, and (c) constrains the *list's
   own length* to 1–12 — Pydantic v2's `Field(min_length=..., max_length=...)`
   works for sequences exactly the way it works for strings.

3. **Understand automatic nested validation**: when you construct
   `SpaceMission(..., crew=[{...}, {...}])` (or, as in this demo, a list
   of already-built `CrewMember(...)` instances), Pydantic validates
   *every element* of the list against `CrewMember`'s own rules before
   the outer `SpaceMission` is considered valid at all. A single invalid
   crew member (say, `age=150`) fails the *whole* `SpaceMission`
   construction, with an error whose `loc` points at exactly which crew
   index and field was wrong (e.g. `("crew", 2, "age")`).

4. **Write mission-wide rules in `model_validator(mode="after")`**, now
   reading `self.crew` as a fully-validated `list[CrewMember]`:
   - `mission_id` prefix check — identical shape to ex1.
   - "At least one Commander or Captain" —
     `any(member.rank in (Rank.CAPTAIN, Rank.COMMANDER) for member in
     self.crew)`, a one-line scan over the nested list.
   - "Long missions need 50% experienced crew" — only checked when
     `self.duration_days > 365`, comparing a *computed count*
     (`sum(1 for member in self.crew if member.years_experience >= 5)`)
     against `len(self.crew) / 2`.
   - "All crew members must be active" — `all(member.is_active for
     member in self.crew)`.

5. **Print nested data in the demo**: `mission.crew` is a real
   `list[CrewMember]` after construction — `for member in mission.crew:
   print(f"- {member.name} ({member.rank.value}) - ...")` walks it like
   any other list of objects, no special "unwrap the nested model" step
   needed.

## Why compute `experienced` before comparing, instead of a one-liner?

```python
experienced = sum(1 for member in self.crew if member.years_experience >= 5)
if experienced < len(self.crew) / 2:
    raise ValueError(...)
```

It could be squeezed onto one `if` line, but naming the intermediate
count (`experienced`) makes the 50%-threshold rule readable at a glance,
and gives future maintainers (or a debugger) a variable to inspect if
this rule is ever suspected of misfiring — worth the extra line for a
rule that directly gates whether a mission is safe to launch.
