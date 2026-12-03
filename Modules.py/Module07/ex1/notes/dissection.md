# Exercise 1 — Code Dissection & Concept Deep Dive

## 1. Why capabilities don't inherit from `Creature`

```python
class HealCapability(ABC):
    @abstractmethod
    def heal(self, target: Optional["Creature"] = None) -> str: ...
```

If `HealCapability` inherited from `Creature`, then every healer would
be forced through a *second*, redundant `Creature` in its MRO, and — more
importantly — a capability could never be reused on a non-`Creature`
class later (e.g. a future `Item` that can also `heal()`). Keeping
`HealCapability` a free-standing `ABC` means "can heal" is an orthogonal
trait, not a kind of creature.

## 2. `Optional["Creature"]` and `TYPE_CHECKING`

```python
from typing import TYPE_CHECKING, Optional
if TYPE_CHECKING:
    from ex0.creature import Creature
```

- `Optional["Creature"]` means "a `Creature`, or `None`" — used because
  `heal()`'s `target` parameter is optional (self-heal by default).
- The class name is quoted (`"Creature"`) because it is a **forward
  reference**: at the time Python reads this line, `Creature` has not
  actually been imported at runtime (only inside the `if TYPE_CHECKING`
  block, which never executes when the program runs — only static type
  checkers like `mypy` "see" that branch).
- This avoids a needless runtime import of `ex0.creature` inside a module
  (`capability.py`) that conceptually should not depend on `Creature` at
  all — the dependency exists only for the type checker's benefit.

## 3. Multiple inheritance and the MRO

```python
class Sproutling(Creature, HealCapability):
    def __init__(self) -> None:
        super().__init__("Sproutling", "Grass")
```

Python computes a linear **Method Resolution Order** for `Sproutling`
using the C3 linearization algorithm:

```
Sproutling -> Creature -> HealCapability -> ABC -> object
```

`super().__init__(...)` does not mean "call my parent's `__init__`" —
it means "call the *next* `__init__` in the MRO after `Sproutling`",
which is `Creature.__init__`. Since `HealCapability` never defines its
own `__init__`, nothing is lost by not explicitly chaining into it.

Both `Creature` and `HealCapability` are built on `ABCMeta` (via `ABC`),
so there is no **metaclass conflict** — Python can only create a class
combining two parents if their metaclasses are identical or one is a
subclass of the other; here they're literally the same (`ABCMeta`).

## 4. Combined abstractness: two contracts, one class

`Sproutling` inherits *two* abstract methods it must fill in:
`Creature.attack()` and `HealCapability.heal()`. Until *both* are
overridden, `Sproutling` remains abstract and `Sproutling()` raises
`TypeError`. This is Python's ABC machinery tracking
`__abstractmethods__` as a *set*, accumulated from every base class —
not just the immediate parent.

## 5. Persistent state driving polymorphic behaviour

```python
class Shiftling(Creature, TransformCapability):
    def __init__(self) -> None:
        super().__init__("Shiftling", "Normal")
        self.transformed = False

    def attack(self) -> str:
        if self.transformed:
            return f"{self.name} performs a boosted strike!"
        return f"{self.name} attacks normally."
```

`self.transformed` is ordinary Python instance state — nothing special
about it syntactically — but it changes what `attack()` *means* for this
particular object over time:

1. `Shiftling()` → `transformed = False` → `attack()` says "attacks
   normally."
2. `.transform()` → sets `transformed = True`, returns a flavour string.
3. `attack()` called again on the **same object** → now branches into
   "performs a boosted strike!" because it reads the attribute that was
   just mutated.
4. `.revert()` → sets `transformed = False` again.

This is the "memory" pattern in miniature (formalized properly with
closures in Module10's Memory Depths exercise): an object's *methods*
change behaviour because its *attributes* changed, not because the code
of the method changed.

## 6. Covariant return types in the factories

```python
class HealingCreatureFactory(CreatureFactory):
    def create_base(self) -> Sproutling:
        return Sproutling()
```

`CreatureFactory.create_base` is declared to return `Creature`.
`HealingCreatureFactory.create_base` overrides it to return the more
specific `Sproutling`. This is allowed — and considered correct by
`mypy --strict` — because `Sproutling` **is a** `Creature`: any code that
expected a `Creature` back is still perfectly happy receiving a
`Sproutling`. This narrowing is what lets `capacitor.py` call
`base.heal()` directly: mypy tracks the *precise* return type through
the concrete factory, not just the abstract contract.

## 7. Reading `capacitor.py`'s flow

```python
def test_healing(factory: HealingCreatureFactory) -> None:
    base = factory.create_base()      # -> Sproutling
    print(base.describe())            # Creature.describe (inherited)
    print(base.attack())              # Sproutling.attack (overridden)
    print(base.heal())                # Sproutling.heal (overridden)
```

Every line calls a method whose *implementation* is resolved dynamically
based on `base`'s actual runtime class, but whose *availability* is
guaranteed statically because `factory`'s type is precise enough for
mypy to know `create_base()` returns something with a `.heal()` method.
