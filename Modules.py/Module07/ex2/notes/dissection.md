# Exercise 2 — Code Dissection & Concept Deep Dive

## 1. `isinstance()` against a capability, not a concrete class

```python
class AggressiveStrategy(BattleStrategy):
    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, TransformCapability)
```

This never mentions `Shiftling` or `Morphagon` by name. Because
`Shiftling(Creature, TransformCapability)`, an instance of `Shiftling`
*is* an instance of `TransformCapability` too — multiple inheritance
means an object satisfies `isinstance` checks for **every** class in its
MRO, not just the "primary" one. This is what lets `AggressiveStrategy`
work for *any* current or future family that mixes in
`TransformCapability`, without the strategy code ever changing.

## 2. `isinstance` as a type-narrowing tool for mypy

```python
def act(self, creature: Creature) -> None:
    if not isinstance(creature, TransformCapability):
        raise InvalidStrategyError(...)
    print(creature.transform())   # mypy now knows this exists
```

`creature`'s declared type is `Creature`, which has no `.transform()`
method. Without the `isinstance` guard, `mypy --strict` would reject
`creature.transform()` outright. The `if not isinstance(...): raise`
pattern is understood by mypy as **narrowing**: after that line, within
the rest of the function, `creature`'s type is refined to the
intersection of `Creature` *and* `TransformCapability` — so
`.transform()`, `.attack()`, and `.revert()` are all valid without a
single `# type: ignore` or `cast(...)`.

## 3. Why `act()` re-checks instead of trusting `is_valid()`

```python
def act(self, creature: Creature) -> None:
    if not isinstance(creature, TransformCapability):
        raise InvalidStrategyError(...)
```

`act()` never calls `self.is_valid(creature)` internally — it repeats
the check. Two reasons:

1. **Defense in depth**: `act()` can be called directly by any code that
   has a `BattleStrategy` and a `Creature`, without going through
   `battle()`. It should not corrupt state or crash with an unrelated
   `AttributeError` if misused.
2. **Type narrowing needs the check textually present**: mypy narrows
   based on the *actual* `isinstance` call it sees in that function's
   control flow — calling `self.is_valid(creature)` (which internally
   does the check) would not narrow `creature`'s type here, because
   mypy cannot see through an arbitrary method call to know it implies
   `isinstance`.

## 4. The custom exception

```python
class InvalidStrategyError(Exception):
    """Raised when a BattleStrategy.act() is called on an unfit Creature."""
```

An empty subclass of `Exception` still creates a **distinct, catchable
type** — `except InvalidStrategyError:` will not accidentally swallow
unrelated bugs (like a `TypeError` from a real programming mistake
elsewhere), the way a bare `except Exception:` would. The docstring
serves as the class's entire "body"; Python classes with only a
docstring and no other statements are perfectly valid.

## 5. `itertools.combinations` for a round robin

```python
for (creature1, strategy1), (creature2, strategy2) in combinations(
    fighters, 2
):
```

`combinations(fighters, 2)` yields every 2-element subset of `fighters`,
in order, without repeating a pair and without pairing an element with
itself: for `[A, B, C]` it yields `(A, B)`, `(A, C)`, `(B, C)` — exactly
"everyone fights everyone else once," which is precisely what the
subject asks for. Writing this by hand would be a nested loop with an
`if i < j` guard; `combinations` expresses the same intent in one line
and is impossible to get subtly wrong (e.g. double-counting a pair).

The **tuple unpacking** in the `for` target —
`(creature1, strategy1), (creature2, strategy2)` — destructures each of
the two 2-tuples that `combinations` yields, one level deeper than a
plain `for pair in combinations(...)` would, so the body can refer to
`creature1`/`strategy1` directly instead of indexing `pair[0][0]`.

## 6. Aborting a tournament cleanly

```python
try:
    strategy1.act(creature1)
    strategy2.act(creature2)
except InvalidStrategyError as error:
    print(f"Battle error, aborting tournament: {error}")
    return
```

`str(error)` (implicitly used by the f-string) returns the message that
was passed to `InvalidStrategyError(...)` when it was raised — Python's
base `Exception.__str__` returns its first constructor argument
verbatim. The `return` inside `battle()` stops the function immediately,
which also exits the surrounding `for` loop — no further pairs are
attempted once one has failed, matching "aborting tournament" rather
than "skip this pair and continue."

## 7. Reading `Opponent = tuple[CreatureFactory, BattleStrategy]`

This is a **type alias**: a short, meaningful name standing in for a
more verbose type expression. `list[Opponent]` in `battle()`'s signature
reads far more clearly than repeating
`list[tuple[CreatureFactory, BattleStrategy]]` at every call site, and
it documents, in one place, exactly what an "opponent" *is* for this
module: a recipe for building a creature, paired with the tactic it
will use.
