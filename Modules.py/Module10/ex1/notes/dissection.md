# Exercise 1 — Code Dissection & Concept Deep Dive

## 1. "Functions are first-class citizens" — what that phrase cashes out to

In Python, a function object (`fireball`, `heal`, `spell_combiner`, ...)
can be:

- **assigned to a variable**: `combined = spell_combiner(fireball, heal)`
- **passed as an argument**: `spell_combiner(fireball, heal)` — `fireball`
  and `heal` are just values being passed in, exactly like passing an
  `int` or a `str`.
- **returned from a function**: `spell_combiner` returns `combined`.
- **stored in a data structure**: `spell_sequence`'s parameter is
  `list[Spell]` — a plain list whose elements happen to be functions.

None of this requires special syntax — it's a direct consequence of
functions being ordinary objects in Python, with no distinction in
"first-class-ness" from an `int` or a `dict`.

## 2. `Callable[[str, int], str]` — reading a Callable type hint

```python
Spell = Callable[[str, int], str]
```

`Callable[[ParamTypes...], ReturnType]` describes "a callable that takes
these parameter types, in this order, and returns this type." Here:
`Callable[[str, int], str]` means "call it with a `str` then an `int`,
and it gives back a `str`" — exactly the shape of `fireball` and `heal`.
This is imported from `collections.abc` (as the general instructions for
this module say to) rather than from `typing`, because `typing.Callable`
is a deprecated alias for `collections.abc.Callable` as of modern Python
— the ABC itself now supports the `[...]` subscript syntax directly.

## 3. Closures: how the inner function remembers its outer arguments

```python
def power_amplifier(base_spell: Spell, multiplier: int) -> Spell:
    def amplified(target: str, power: int) -> str:
        return base_spell(target, power * multiplier)
    return amplified
```

`amplified` refers to `base_spell` and `multiplier` — neither of which
is one of *its own* parameters. They're parameters of the *enclosing*
function, `power_amplifier`. When `power_amplifier` returns `amplified`,
Python doesn't throw away `base_spell`/`multiplier` even though
`power_amplifier`'s own call has finished — `amplified` carries a
**closure**: a reference to the specific `base_spell` and `multiplier`
values that were in scope when *this particular* `amplified` was
created. Call `power_amplifier(fireball, 3)` and
`power_amplifier(heal, 5)` separately, and you get back two independent
functions, each remembering its *own* `base_spell`/`multiplier` — this
is explored in full in Module10's next exercise, Memory Depths.

## 4. Why the inner function is returned, not its result

```python
def spell_combiner(spell1: Spell, spell2: Spell) -> Callable[[str, int], tuple[str, str]]:
    def combined(target: str, power: int) -> tuple[str, str]:
        return spell1(target, power), spell2(target, power)
    return combined            # <-- combined itself, not combined(...)
```

`return combined` (no parentheses) returns the function object.
`return combined(...)` (with parentheses and arguments) would instead
*call* it immediately and return whatever string/tuple it produced —
completely different, and wrong for this exercise, since
`spell_combiner`'s whole job is to *build a reusable spell*, to be cast
later, possibly many times, with different `target`/`power` values each
time — not to cast anything itself.

## 5. `conditional_caster`'s predicate: same shape, different meaning

```python
Condition = Callable[[str, int], bool]

def conditional_caster(condition: Condition, spell: Spell) -> Spell:
    def guarded(target: str, power: int) -> str:
        if not condition(target, power):
            return "Spell fizzled"
        return spell(target, power)
    return guarded
```

`condition` takes the *same two arguments* as a spell (`target`,
`power`) but returns `bool` instead of `str` — it's a **predicate**:
a function whose entire purpose is to answer a yes/no question about
its inputs. Reusing the same `(target, power)` argument shape for both
`condition` and `spell` is deliberate: it means `guarded` can forward
its own `target`/`power` to *both* of them unchanged, without any
translation step.

## 6. `spell_sequence`'s list comprehension over callables

```python
def spell_sequence(spells: list[Spell]) -> Callable[[str, int], list[str]]:
    def cast_all(target: str, power: int) -> list[str]:
        return [spell(target, power) for spell in spells]
    return cast_all
```

`spells` is a `list[Spell]` — a list whose *elements are functions*.
`[spell(target, power) for spell in spells]` iterates that list and
*calls* each element in turn, exactly as it would if `spells` held
numbers and the comprehension did arithmetic on each — calling a
variable that happens to hold a function uses the exact same `(...)`
syntax as calling a function referenced by its own name. There is
nothing special here beyond "a list can hold functions, and you can
call whatever a loop variable is currently bound to."
