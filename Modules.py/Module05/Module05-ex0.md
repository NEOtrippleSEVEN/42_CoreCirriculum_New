# Module 05 — Polymorphic Data Streams · ex0 kit

Two parts: **the concepts ex0 actually tests** (priority-ordered), then **the build recipe**.
Examples here are deliberately *not* the Data Processor — learn the pattern on a toy, apply it yourself in the exercise.

---

## Priorities first

ex0 tests five things. Learn the P1 rows cold; the rest is secondary.

| Tier | Concept | Why ex0 needs it |
|------|---------|------------------|
| **P1** | ABC + `@abstractmethod` (+ can't-instantiate rule) | `DataProcessor` is the abstract base |
| **P1** | Overriding in subclasses | 3 processors override `validate` / `ingest` |
| **P1** | 3.10 unions `|`, `Any`, builtin generics | every signature in the project |
| **P1** | `raise` on bad data | `ingest` must reject invalid input |
| **P1** | FIFO list + rank counter | `output` returns the oldest item + its rank |
| **P2** | Incompatible-override warning (Liskov) | intentional mypy warning; defense question |
| **P3** | Aliases, `NewType`, `Callable`, abstract `@property` | not used in ex0 — park them |

> Reprioritization note: your `typing_unions.md` spends most of its length on `NewType` / `Callable` / aliases — all **P3** here. None appear in ex0. The five P1 rows are what the moulinette and the live defense hit.

---

## P1 · Abstract Base Class

> A class you can't instantiate. It lists methods every subclass **must** implement — miss one and you get a `TypeError`.

```py
from abc import ABC, abstractmethod

class Animal(ABC):
    @abstractmethod
    def sound(self) -> str: ...        # no body → subclass MUST override

    def describe(self) -> str:         # concrete → inherited as-is
        return f"I say {self.sound()}"

class Dog(Animal):
    def sound(self) -> str:
        return "Bark"

Animal()           # TypeError: can't instantiate abstract class
Dog().describe()   # "I say Bark"  ← reuses the concrete method
```

**For ex0:** `DataProcessor(ABC)` — `validate` and `ingest` are `@abstractmethod`; `output` is **concrete** (written once, shared by all three subclasses).

---

## P1 · Type hints — the 3.10 way

> Annotate expected types. This project is Python 3.10+ with flake8 + mypy, so use **builtin generics** and the **pipe**, not `typing.List` / `Optional` / `Tuple`.

```py
from typing import Any

def tag(x: int | float) -> str:        # union with |
    return str(x)

pair: tuple[int, str] = (0, "ok")      # lowercase builtin generics
rows: list[dict[str, str]] = []
def handle(x: Any) -> bool: ...        # Any = "literally any type"
```

| Old style (your notes) | This project |
|------------------------|--------------|
| `List[int]` | `list[int]` |
| `Tuple[int, str]` | `tuple[int, str]` |
| `Optional[str]` | `str \| None` |

**For ex0:** base methods take `Any`; `output` returns `tuple[int, str]`; each subclass narrows its own `ingest` to the types it accepts.

---

## P1 · raise — reject bad data

```py
def withdraw(balance: int, amount: int) -> int:
    if amount > balance:
        raise ValueError("Insufficient funds")   # stop, with a message
    return balance - amount
```

A custom exception is often cleaner to point at during a defense:

```py
class ImproperData(Exception): ...

raise ImproperData("Improper numeric data")
```

**For ex0:** if `ingest` is handed data that wouldn't pass `validate`, it must `raise`.

---

## P1 · FIFO queue + a rank counter

> "Oldest out first" = a queue. A plain `list` does it: `append` to add, `pop(0)` to remove the oldest. A separate counter records the order things arrived/left.

```py
class Dispenser:
    def __init__(self) -> None:
        self._items: list[str] = []
        self._rank: int = 0

    def add(self, value: str) -> None:
        self._items.append(value)          # newest goes to the end

    def take(self) -> tuple[int, str]:
        rank = self._rank
        self._rank += 1
        return rank, self._items.pop(0)     # oldest comes off the front
```

**For ex0:** this is the shape of every processor's internal store and what `output` does.
Constraint: **no `deque`** — `collections` is not an authorized import (only `abc`, `typing`). A list is enough.

---

## P2 · The intentional mypy warning (defense bait)

> When a subclass **narrows** an overridden parameter (`Any` → `int | float`), mypy flags an *incompatible override*. By the Liskov substitution principle a subtype should accept **at least** what the base accepts (widen, never narrow). The subject triggers this on purpose — don't suppress it; be ready to explain it.

```py
class Base:
    def take(self, data: Any) -> None: ...

class Narrow(Base):
    def take(self, data: int) -> None: ...   # mypy: incompatible override (expected)
```

---

## P3 · Park these (real, but not ex0)

Type aliases (`type Vector = list[float]`), `NewType`, `Callable[[...], ...]`, abstract `@property`.
Keep your existing notes — just don't spend ex0 hours here.

---

# ex0 build recipe — the scaffold

File: `ex0/data_processor.py` · Imports allowed: `abc`, `typing`.
The skeleton and signatures are below; **the method bodies are yours to write.**

### Step 1 — public surface (transcribe the spec exactly)

```py
from abc import ABC, abstractmethod
from typing import Any


class DataProcessor(ABC):
    @abstractmethod
    def validate(self, data: Any) -> bool: ...

    @abstractmethod
    def ingest(self, data: Any) -> None: ...

    def output(self) -> tuple[int, str]:
        ...   # concrete — pop the oldest stored item, return (rank, value)
```

### Step 2 — the three narrowed `ingest` signatures

The subject describes the accepted types in prose; translate, then **verify each against the text**:

- `NumericProcessor.ingest(self, data: int | float | list[int | float]) -> None`
- `TextProcessor.ingest(self, data: str | list[str]) -> None`
- `LogProcessor.ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None`

### Step 3 — storage shape (decide in `__init__`)

- `self._items: list[str]` — data converted to strings, FIFO
- `self._rank: int = 0` — the processing-rank counter
- division of labour: `validate` stays pure (no mutation) · `ingest` validates → converts → appends · `output` pops + stamps

### Step 4 — fill bodies in this order, run after each

1. `validate` — return `True` only if `data` matches this processor's accepted types. *(your logic)*
2. `ingest` — `if not self.validate(data): raise ...`; otherwise convert each element to `str` and store. *(your logic — the LogProcessor's `"LEVEL: message"` formatting is the trickiest, read the example output closely)*
3. `output` — remove the oldest, return `(rank, value)`. *(your logic)*

### Step 5 — pin the rank semantics from the example

Before trusting anything, answer in one line: in `output`'s `tuple[int, str]`, **which element is the rank and which is the value**, and is the rank stamped when an item is *ingested* or when it's *output*? Read the `Numeric value 0: 1` lines and the ex2 `item_3 / item_4` JSON keys — they disagree subtly, and that tells you the answer. Then write a `main()` that reproduces the subject's printed run.

### Step 6 — finish

`flake8 .` and `mypy .` clean — **except** the one expected incompatible-override warning. Then rewrite the whole file from blank. If you can't reproduce it cold, you don't own it yet.
