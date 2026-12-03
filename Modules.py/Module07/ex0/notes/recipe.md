# Exercise 0 — Creature Factory: Build Recipe

## Goal

Build a small trading-card-style system where creatures belong to
*families* (a base form and an evolved form) and are only ever created
through a *factory*, never instantiated directly by client code. This is
the **Abstract Factory** design pattern.

## Ingredients (building blocks)

| Piece | Role |
|---|---|
| `Creature` (ABC) | Shared contract: every creature has a `name`, a `type`, an abstract `attack()`, and a concrete `describe()`. |
| `Flameling`, `Pyrodon` | Concrete Fire family (base, evolved). |
| `Aquabub`, `Torragon` | Concrete Water family (base, evolved). |
| `CreatureFactory` (ABC) | Shared contract: `create_base()` and `create_evolved()`. |
| `FlameFactory`, `AquaFactory` | Concrete factories, one per family. |
| `ex0/__init__.py` | The package's public "front door" — only re-exports factories. |
| `battle.py` | Client code, at the repo root, that only ever talks to factories. |

## Step-by-step recipe

1. **Define the abstract product** (`creature.py`): `Creature(ABC)` holds
   the state every creature needs (`name`, `type`) in `__init__`, declares
   `attack()` as `@abstractmethod` (subclasses *must* implement it), and
   provides `describe()` as an ordinary method because every subclass
   wants the exact same description logic — no need to repeat it.

2. **Implement the concrete products**: each of `Flameling`, `Pyrodon`,
   `Aquabub`, `Torragon` subclasses `Creature`, calls `super().__init__(...)`
   with its fixed name/type, and implements `attack()` with its own
   flavour text. Nothing here is configurable from outside — a
   `Flameling` is always a `Flameling`.

3. **Define the abstract factory** (`factory.py`): `CreatureFactory(ABC)`
   declares two abstract methods, `create_base()` and `create_evolved()`.
   This is the contract that lets client code work with *any* family
   without knowing which one.

4. **Implement one concrete factory per family**: `FlameFactory` builds
   `Flameling`/`Pyrodon`; `AquaFactory` builds `Aquabub`/`Torragon`. Each
   factory method is a one-liner that returns `SomeCreature()` — the
   factory's only job is *which class to instantiate*.

5. **Lock down the package's public surface** (`__init__.py`): re-export
   only `CreatureFactory`, `FlameFactory`, `AquaFactory`. The `Creature`
   subclasses are still technically reachable via `ex0.creature.Flameling`
   if someone digs, but `from ex0 import Flameling` fails — the intended
   entry point is only the factory.

6. **Write the client** (`battle.py`, at the repo root, *outside* the
   package): import only from `ex0` (never `ex0.creature`), instantiate
   the two factories, and drive everything through
   `factory.create_base()` / `factory.create_evolved()`.

## Why this shape?

If a new family (say, `LeafFactory`) shows up tomorrow, `battle.py`
does not change at all — it already knows how to drive *any*
`CreatureFactory`. That's the entire point of the pattern: the *creation*
logic is swapped out, the *usage* logic stays untouched.

## Common pitfall

Exporting a concrete class from `__init__.py` "just to make imports
shorter" defeats the exercise — the whole point is that client code is
physically prevented from doing `Flameling()` directly and is forced
through a factory.
