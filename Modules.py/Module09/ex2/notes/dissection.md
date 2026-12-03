# Exercise 2 — Code Dissection & Concept Deep Dive

## 1. `list[CrewMember]` as a field type

```python
crew: list[CrewMember] = Field(min_length=1, max_length=12)
```

This is Python's built-in generic-list syntax (`list[X]`, available
without importing `List` from `typing` since Python 3.9+), combined
with a Pydantic model as the element type. Pydantic inspects the
*inner* type argument (`CrewMember`) and knows to treat each element of
the incoming list as something that must independently satisfy
`CrewMember`'s schema — this is **recursive validation**: Pydantic
doesn't just check "is this a list", it validates *into* the list.

## 2. What actually happens during nested construction

```python
SpaceMission(
    ...,
    crew=[
        CrewMember(member_id="CM001", name="Sarah Connor", rank=Rank.COMMANDER, ...),
        ...
    ],
)
```

Even though this demo passes already-constructed `CrewMember` instances
(so each one was already validated the moment `CrewMember(...)` ran),
Pydantic would do the same recursive validation if you instead passed
plain dicts: `crew=[{"member_id": "CM001", "name": "Sarah Connor", ...}, ...]` —
each dict would be validated and converted into a real `CrewMember`
object as part of building the `SpaceMission`. This is exactly what
happens automatically when a `SpaceMission` is built from parsed JSON
(e.g. an API request body): nested dicts become nested model instances,
several levels deep, with a single top-level `SpaceMission(**payload)`
call.

## 3. Where a nested error points

If one crew member's data were invalid — say `age=150` (violating
`le=80`) — the resulting `ValidationError`'s `.errors()` entry would
have a `loc` (location) like `("crew", 0, "age")`: a tuple showing the
exact path through the nested structure to the offending value (`crew`
field → index `0` of the list → the `age` field of that element). This
precise addressing is what makes nested Pydantic models practical for
real APIs — a client can be told *exactly* which nested object and
field was wrong, not just "something in the request was invalid."

## 4. Reading `self.crew` inside the "after" validator

```python
@model_validator(mode="after")
def check_mission_rules(self) -> "SpaceMission":
    has_leader = any(
        member.rank in (Rank.CAPTAIN, Rank.COMMANDER)
        for member in self.crew
    )
```

By the time this method runs, `self.crew` is guaranteed to be a
`list[CrewMember]` where **every** element already passed its own
validation (age in range, rank a real enum member, etc.) — the
mission-level validator never has to defensively check "is this really
a `CrewMember`?" It can go straight to business logic: `any(...)` short
circuits on the first crew member whose `rank` is `CAPTAIN` or
`COMMANDER`, giving an `O(n)` check with no manual loop/flag variable.

## 5. `Rank.CAPTAIN` vs. `Rank.COMMANDER` — enum membership test

```python
member.rank in (Rank.CAPTAIN, Rank.COMMANDER)
```

`member.rank` is a genuine `Rank` enum member (Pydantic already
converted/validated it as part of building that `CrewMember`). Testing
membership against a tuple of enum members (`in (A, B)`) is the
idiomatic way to express "is this one of these specific values" —
clearer than chaining `member.rank == Rank.CAPTAIN or member.rank ==
Rank.COMMANDER`, and trivially extensible if a third qualifying rank
were ever added.

## 6. The conditional rule: only checked sometimes

```python
if self.duration_days > 365:
    experienced = sum(
        1 for member in self.crew if member.years_experience >= 5
    )
    if experienced < len(self.crew) / 2:
        raise ValueError(...)
```

Notice this rule is nested *inside* an `if self.duration_days > 365:` —
short missions never even compute `experienced`, let alone enforce the
threshold. This mirrors the subject precisely ("Long missions (> 365
days) need 50% experienced crew") and is a reminder that
`model_validator` bodies are ordinary Python: conditional rules, rules
that only apply in certain states, and rules that short-circuit early
are all just normal control flow, not special Pydantic syntax.

## 7. `len(self.crew) / 2` — a float threshold on purpose

`/` (true division) is used deliberately instead of `//` (floor
division): for a 3-person crew, `3 / 2 == 1.5`, so `experienced < 1.5`
requires **2** experienced members to pass (since `experienced` is an
integer count, `1 < 1.5` fails the "at least half" bar while `2 < 1.5`
does not [is not true, so no error is raised]). Using floor division
(`3 // 2 == 1`) would have silently required only 1 out of 3 — a
materially weaker safety bar than "at least half" actually means for an
odd-sized crew.
