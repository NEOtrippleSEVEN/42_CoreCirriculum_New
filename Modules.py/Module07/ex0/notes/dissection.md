# Exercise 0 — Code Dissection & Concept Deep Dive

## 1. `abc.ABC` and `@abstractmethod`

```python
from abc import ABC, abstractmethod

class Creature(ABC):
    @abstractmethod
    def attack(self) -> str:
        raise NotImplementedError
```

- Inheriting from `ABC` makes the class **abstract**: Python raises
  `TypeError: Can't instantiate abstract class Creature with abstract
  method attack` the moment someone tries `Creature("x", "y")` directly.
- `@abstractmethod` marks a method that every *concrete* (non-abstract)
  subclass **must** override. If `Pyrodon` forgot to define `attack()`,
  it would itself become uninstantiable — Python enforces the contract
  for you, at object-creation time, not just "by convention".
- The `raise NotImplementedError` body is never actually executed (a
  concrete subclass always overrides it) — it is there purely so the
  method still "reads" correctly if inspected directly and to signal
  intent to any reader.

## 2. Abstract method vs. concrete method in the same class

```python
class Creature(ABC):
    @abstractmethod
    def attack(self) -> str: ...

    def describe(self) -> str:
        return f"{self.name} is a {self.type} type Creature"
```

`describe()` has **no** `@abstractmethod` decorator, so it behaves like
a normal inherited method — every subclass gets it for free and does
not need to (and should not) redefine it. This is the classic split in
an abstract base class: *abstract methods* are "each subclass must
answer this differently"; *concrete methods* are "the answer is the
same for everyone, so write it once, here".

## 3. The Abstract Factory pattern

```python
class CreatureFactory(ABC):
    @abstractmethod
    def create_base(self) -> Creature: ...
    @abstractmethod
    def create_evolved(self) -> Creature: ...

class FlameFactory(CreatureFactory):
    def create_base(self) -> Creature:
        return Flameling()
    def create_evolved(self) -> Creature:
        return Pyrodon()
```

The factory's methods are declared to return `Creature` (the *abstract*
type), not `Flameling` (the *concrete* type). This is intentional: any
code that receives a `CreatureFactory` only ever needs to know it will
get *some* `Creature` back — it never needs to `import Flameling`. This
is what allows `battle.py` to write one function, `test_factory`, that
works for every family without an `if`/`elif` chain on family name.

## 4. Controlling the package's public API with `__init__.py`

```python
# ex0/__init__.py
from .factory import AquaFactory, CreatureFactory, FlameFactory
__all__ = ["CreatureFactory", "FlameFactory", "AquaFactory"]
```

- When Python imports a package (a directory with an `__init__.py`),
  it executes that file first. Whatever names are bound in it become
  attributes of the package object itself.
- `from ex0 import FlameFactory` works because `FlameFactory` was
  imported *into* `ex0/__init__.py`'s namespace by the line above.
- `from ex0 import Flameling` fails with `ImportError` because
  `Flameling` was never imported into `__init__.py` — it only exists
  inside the `ex0.creature` submodule.
- `__all__` additionally documents (and restricts, for `from ex0 import
  *`) what the package considers "public". Combined with only importing
  the factories, this is how the exercise enforces "the package cannot
  expose concrete Creature directly" — it's a convention backed by an
  actual `ImportError`, not just a comment.

## 5. Walking through `battle.py`

```python
def test_factory(factory: CreatureFactory) -> None:
    print("Testing factory")
    for creature in (factory.create_base(), factory.create_evolved()):
        print(creature.describe())
        print(creature.attack())
    print()
```

- The parameter is typed `CreatureFactory` — the *abstract* base — so
  this single function accepts `FlameFactory()`, `AquaFactory()`, or any
  future factory, unmodified. This is polymorphism doing its job: the
  call `factory.create_base()` runs different code depending on the
  *actual* object passed in, even though the source line never changes.
- `creature.describe()` and `creature.attack()` are called without ever
  checking `isinstance(creature, Flameling)` anywhere — the caller does
  not need to know, or care, which concrete class it is holding.

```python
def test_battle(factory1: CreatureFactory, factory2: CreatureFactory) -> None:
    fighter1 = factory1.create_base()
    fighter2 = factory2.create_base()
    ...
    print(fighter1.attack())
    print(fighter2.attack())
```

Same idea, extended to two independent factories at once — the function
has no knowledge of "Fire" or "Water" anywhere in its body.

## 6. How the pieces come together at runtime

1. `battle.py` calls `FlameFactory()` → builds a `FlameFactory` instance
   (cheap: it has no state of its own).
2. `flame_factory.create_base()` runs `FlameFactory.create_base`, which
   returns `Flameling()` — a *new* `Creature` instance with
   `name="Flameling"`, `type="Fire"`.
3. `creature.describe()` runs `Creature.describe` (inherited, not
   overridden), formatting the two attributes set in step 2.
4. `creature.attack()` runs `Flameling.attack` (overridden), because
   Python always looks up methods on the *actual* runtime class first —
   this dynamic dispatch is what makes step 3 of `test_factory` work
   identically for every family without a type check.
