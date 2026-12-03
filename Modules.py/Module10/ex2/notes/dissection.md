# Exercise 2 — Code Dissection & Concept Deep Dive

## 1. What "closure" actually means, mechanically

```python
def mage_counter() -> Callable[[], int]:
    count = 0
    def counter() -> int:
        nonlocal count
        count += 1
        return count
    return counter
```

When Python executes `counter()`'s `def`, it notices that `counter`'s
body refers to `count`, a name that isn't a parameter or local variable
of `counter` itself, but *is* a local variable of the enclosing
`mage_counter`. Python then builds `counter` as a **closure**: alongside
its code, it carries a reference to a "cell" holding `count`'s current
value. This cell is *not* destroyed when `mage_counter()` returns
(which would normally happen to local variables) — because `counter`
still references it, Python's garbage collector keeps it alive for as
long as `counter` itself exists. `func.__closure__` (a tuple of these
cells) is how you could inspect this from outside, if curious.

## 2. Why `count += 1` needs `nonlocal`, but reading doesn't

```python
def enchant(item_name: str) -> str:
    return f"{enchantment_type} {item_name}"   # read-only, no nonlocal
```

vs.

```python
def counter() -> int:
    nonlocal count
    count += 1                                  # read AND reassign
    return count
```

Python decides, **per function, at compile time**, whether each name is
local, global, or a closure reference — by scanning that function's
body for *assignments*. If `counter` had `count += 1` without
`nonlocal`, Python would see the assignment `count = count + 1` and
conclude `count` is meant to be a *new local variable* of `counter` —
and then the *read* half of `count += 1` (evaluating `count` before
adding) would fail with `UnboundLocalError`, because that local `count`
doesn't have a value yet. `nonlocal count` tells Python, explicitly,
"don't create a new local — `count` refers to the nearest enclosing
scope's variable, and assignments to it should write through to that
outer variable." `enchant`, which only ever *reads* `enchantment_type`
and never assigns to it, needs no such declaration — plain reads always
fall back to search enclosing scopes automatically.

## 3. Every call to the outer function creates a fresh, independent cell

```python
counter_a = mage_counter()
counter_b = mage_counter()
counter_a()   # 1
counter_a()   # 2
counter_b()   # 1, unaffected by counter_a
```

Each call to `mage_counter()` runs the `def counter(): ...` statement
*again*, creating a brand-new function object with its *own* fresh
`count` cell (initialized from a fresh `count = 0` in that particular
call's local scope). `counter_a` and `counter_b` are two distinct
function objects, each closing over its own, separate `count` — there
is no shared state between them, which is exactly what "creating two
separate counters must yield independent state" (from the subject)
requires, and is exactly why a single module-level `global count`
variable could *not* satisfy this requirement — there'd only ever be
one `count`, shared by every counter created.

## 4. `memory_vault`'s dict-of-closures, sharing one cell

```python
def memory_vault() -> dict[str, Callable[..., Any]]:
    storage: dict[str, Any] = {}
    def store(key: str, value: Any) -> None:
        storage[key] = value
    def recall(key: str) -> Any:
        return storage.get(key, "Memory not found")
    return {"store": store, "recall": recall}
```

Unlike `mage_counter` (one closure, one piece of state), this function
returns **two** closures — `store` and `recall` — that both reference
the *same* `storage` dict. Neither of them reassigns the name `storage`
itself (`storage = ...`), so neither needs `nonlocal` — they both merely
mutate/read the *contents* of the one dict object `storage` refers to.
Because a single `memory_vault()` call creates one `storage` dict and
hands out two closures that share it, `vault["store"]("secret", 42)`
followed by `vault["recall"]("secret")` correctly retrieves `42` — the
two functions are communicating through the shared cell, entirely
invisibly to any code outside `memory_vault`.

## 5. `Callable[..., Any]` — when a precise signature isn't expressible

```python
def memory_vault() -> dict[str, Callable[..., Any]]:
```

`store` takes `(key: str, value: Any) -> None` and `recall` takes
`(key: str) -> Any` — two genuinely different signatures, but both are
stored as values in the *same* dict, so the dict's value type has to be
one type that covers both. `Callable[..., Any]` ("callable with any
arguments, returning anything") is the honest, general type for "some
function, don't ask exactly what shape" — appropriate here precisely
because the dict is heterogeneous by design; trying to force a single
precise `Callable[[str, ...], ...]` type onto both `store` and `recall`
would either be wrong for one of them or require a more elaborate
`TypedDict`/`Protocol` setup this exercise doesn't call for.
