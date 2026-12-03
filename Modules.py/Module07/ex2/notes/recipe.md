# Exercise 2 — Abstract Strategy: Build Recipe

## Goal

Different creature families act differently in a fight (healers attack
then heal; shapeshifters transform, attack, revert). Instead of putting
`if isinstance(creature, ...)` branches inside the battle loop, extract
"how to act" into its own interchangeable object: the **Strategy**
pattern.

## Ingredients

| Piece | Role |
|---|---|
| `BattleStrategy` (ABC) | Contract: `is_valid(creature) -> bool`, `act(creature) -> None`. |
| `NormalStrategy` | Works for any Creature: just `attack()`. |
| `AggressiveStrategy` | Only for `TransformCapability` creatures: `transform()`, `attack()`, `revert()`. |
| `DefensiveStrategy` | Only for `HealCapability` creatures: `attack()`, `heal()`. |
| `InvalidStrategyError` | Raised by `act()` when the pairing is nonsensical. |
| `tournament.py` | Client script: builds `(factory, strategy)` pairs and runs a round-robin. |

## Step-by-step recipe

1. **Define the strategy contract** (`strategy.py`): `BattleStrategy(ABC)`
   with two abstract methods. `is_valid` is a *pure query* — it never
   raises, it just answers "would this work?". `act` is the *command* —
   it performs the behaviour, and is allowed to fail loudly if asked to
   act on something it doesn't support.

2. **Implement `NormalStrategy`**: `is_valid` always returns `True`
   (any `Creature` can attack), `act` just prints `creature.attack()`.

3. **Implement `AggressiveStrategy` and `DefensiveStrategy`** using
   `isinstance(creature, TransformCapability)` /
   `isinstance(creature, HealCapability)` as the suitability check —
   reusing the exact same capability classes from ex1, imported directly
   from `ex1.capability` (again bypassing `ex1`'s restricted public
   `__init__`, same trick as ex1 reaching into `ex0.creature`).

4. **Raise a dedicated exception on misuse**: `act()` re-checks
   `isinstance(...)` itself (never trusts that the caller already called
   `is_valid`) and raises `InvalidStrategyError` with a message naming
   the creature and the strategy if the check fails. This makes
   `act()` safe to call directly, without forcing every caller to
   remember to call `is_valid` first.

5. **Write `tournament.py`'s `battle()` function**: it accepts a list of
   `(CreatureFactory, BattleStrategy)` tuples — an "opponent" is a
   *recipe* for a creature plus the tactic it will use, not yet a
   concrete `Creature`. It creates one base `Creature` per opponent, then
   uses `itertools.combinations(fighters, 2)` to generate every unique
   pair exactly once (a round robin), printing the pairing and running
   `strategy1.act(creature1)` then `strategy2.act(creature2)` inside a
   `try/except InvalidStrategyError` — if either raises, the tournament
   prints an abort message and stops immediately (`return`), rather than
   continuing with a corrupted battle state.

6. **Compose scenarios in `main()`**: build a handful of `(factory,
   strategy)` lists — one that always succeeds, one that deliberately
   mismatches a strategy to a family to show the error path, and one
   with three-way round-robin — and call `battle()` on each.

## Why `is_valid` *and* `act`'s own check?

They look redundant, but they serve different callers: `is_valid` lets
code *decide* whether to attempt a pairing at all (e.g. to filter a list
of opponents up front, or to build a smarter matchmaking system later)
without touching any state or risking an exception. `act`'s internal
check is what actually *enforces* the rule at the point where it would
matter — it does not blindly trust that some caller, somewhere, already
called `is_valid`.
