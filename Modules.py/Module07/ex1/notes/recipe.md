# Exercise 1 — Capabilities: Build Recipe

## Goal

Give some creatures extra powers (healing, transforming) *without*
tangling that power into the `Creature` class hierarchy itself. A
capability is a separate, independent trait — modeled with **multiple
inheritance** — that a concrete creature opts into alongside `Creature`.

## Ingredients

| Piece | Role |
|---|---|
| `HealCapability` (ABC, standalone) | Contract: `heal(target=None) -> str`. Does **not** inherit from `Creature`. |
| `TransformCapability` (ABC, standalone) | Contract: `transform() -> str` and `revert() -> str`. Also standalone. |
| `Sproutling`, `Bloomelle` | `class X(Creature, HealCapability)` — the Grass healing family. |
| `Shiftling`, `Morphagon` | `class X(Creature, TransformCapability)` — the Normal/Dragon transforming family. |
| `HealingCreatureFactory`, `TransformCreatureFactory` | Concrete factories (from ex0's `CreatureFactory`), one per family. |
| `capacitor.py` | Client script at the repo root. |

## Step-by-step recipe

1. **Define the capabilities as their own hierarchy** (`capability.py`).
   Crucially, `HealCapability(ABC)` and `TransformCapability(ABC)` do
   **not** extend `Creature` — a capability is a trait, not a kind of
   creature. This keeps the two concerns (what a thing *is* vs. what a
   thing *can do*) decoupled, so a capability could later be attached to
   something that is not a `Creature` at all.

2. **Reach into ex0 for the base type**: `from ex0.creature import
   Creature`. Note this bypasses `ex0/__init__.py` on purpose — the
   package's *public* interface (`import ex0`) refuses to hand out
   `Creature`, but submodule access (`ex0.creature`) is still how sibling
   packages that are *allowed* to see internals do so.

3. **Combine with multiple inheritance**:
   `class Sproutling(Creature, HealCapability):`. Python resolves this
   fine because both parents share the same metaclass (`ABCMeta`, via
   `ABC`). `super().__init__(...)` in `Sproutling.__init__` follows the
   Method Resolution Order (MRO) and lands on `Creature.__init__`, since
   `HealCapability` defines no `__init__` of its own.

4. **Implement every abstract method the combined class inherited**: a
   concrete `Sproutling` must supply `attack()` (from `Creature`) *and*
   `heal()` (from `HealCapability`) — leaving either one unimplemented
   keeps the class abstract and Python refuses to instantiate it.

5. **Make the transform capability stateful**: `Shiftling` and
   `Morphagon` each keep a plain instance attribute,
   `self.transformed: bool`, set in `__init__`. `transform()` flips it
   `True`, `revert()` flips it back `False`, and `attack()` branches on
   it. This is "persistent state that impacts `attack`" from the
   subject: the *same* creature object behaves differently over time
   depending on what has been done to it.

6. **Write the factories** (`factory.py`): both inherit from ex0's
   `CreatureFactory` (imported through `ex0`'s public interface, since
   that one *is* exported) and narrow the return type of `create_base`/
   `create_evolved` to the concrete class (e.g. `-> Sproutling` instead
   of the abstract `-> Creature`). This is a *covariant return type*
   override — legal because `Sproutling` **is a** `Creature` — and it is
   what lets `capacitor.py` call `.heal()` on the result without a type
   check or cast.

7. **Lock down `ex1/__init__.py`** to re-export only
   `HealingCreatureFactory` and `TransformCreatureFactory` — same rule as
   ex0, applied again.

8. **Drive it from `capacitor.py`**: create each factory, pull out
   `create_base()`/`create_evolved()`, and call `describe()`, `attack()`,
   plus the capability-specific method(s) in the order the subject's
   scenario describes (heal family: describe → attack → heal; transform
   family: describe → attack → transform → attack again → revert).

## Why type the factory parameter concretely?

`test_healing(factory: HealingCreatureFactory)` — not the abstract
`CreatureFactory` — is a deliberate choice. If it were typed with the
abstract base, `factory.create_base()` would only be known (by mypy) to
return a `Creature`, which has no `.heal()` method, forcing an unsafe
cast. Typing against the concrete factory keeps the whole call chain
statically verifiable end to end.
