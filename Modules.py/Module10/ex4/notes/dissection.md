# Exercise 4 — Code Dissection & Concept Deep Dive

## 1. What `@decorator` above a `def` actually does

```python
@spell_timer
def fireball() -> str:
    ...
```

is exactly equivalent to:

```python
def fireball() -> str:
    ...
fireball = spell_timer(fireball)
```

`spell_timer` is called *once*, immediately, with the original
`fireball` function as its argument, and whatever it returns
(`wrapper`) is what the name `fireball` is rebound to. Every later call
`fireball()` in the program is actually calling `wrapper()` — the
original function still exists, but only `wrapper` holds a direct
reference to it (as the closed-over `func` variable), and only
`wrapper` decides *if and when* to call it.

## 2. Why a decorator *factory* needs three nested `def`s

```python
def power_validator(min_power: int) -> Callable[[Callable[..., str]], Callable[..., str]]:
    def decorator(func: Callable[..., str]) -> Callable[..., str]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> str:
            ...
        return wrapper
    return decorator
```

`@power_validator(min_power=10)` first *calls* `power_validator(10)` —
this returns `decorator`, a genuine decorator (a function that takes a
function and returns a function). *That* is what actually decorates
`cast_spell`: `cast_spell = decorator(cast_spell)`, which in turn
returns `wrapper`. Three levels: `power_validator` closes over
`min_power`; `decorator` closes over `func` (the function actually
being wrapped); `wrapper` is what runs on every call, with access to
both via closure. This is the same "return a function" pattern from
Higher Realm (ex1) and the same closure mechanics from Memory Depths
(ex2), composed together — a decorator factory *is* a higher-order
function whose returned decorator *is itself* a closure-producing
higher-order function.

## 3. `*args, **kwargs` — forwarding an unknown call signature

```python
def wrapper(*args: Any, **kwargs: Any) -> str:
    ...
    return func(*args, **kwargs)
```

`wrapper` has to work for *any* decorated function, regardless of how
many parameters it takes or what they're named — `fireball()` takes
none, `cast_spell(self, spell_name, power)` takes three. `*args`
collects all positional arguments into a tuple; `**kwargs` collects all
keyword arguments into a dict. `func(*args, **kwargs)` then **unpacks**
them back out, forwarding exactly what `wrapper` received, unchanged,
to the real function — this is what makes one `wrapper` implementation
generic enough to sit in front of any callable.

## 4. `functools.wraps` — copying identity across the wrap

```python
@wraps(func)
def wrapper(*args: Any, **kwargs: Any) -> str:
    ...
```

`@wraps(func)` is itself a decorator (applied to `wrapper`, using
`func` — the function *being* wrapped — as its argument). It copies
`func.__name__`, `func.__doc__`, `func.__module__`, and a few other
attributes onto `wrapper`, and sets `wrapper.__wrapped__ = func`.
Without it, `fireball.__name__` after decoration would be `"wrapper"`
for *every* decorated function in the program — indistinguishable from
each other to anything that introspects them (debuggers, `help()`,
other decorators that check `__name__`). `spell_timer`'s own
`print(f"Casting {func.__name__}...")` line doesn't depend on `@wraps`
at all (it reads the inner `func` directly, which was never renamed) —
`@wraps` matters for code *outside* the decorator that only ever sees
the final, wrapped `fireball` name.

## 5. `power = kwargs.get("power", args[-1] if args else 0)`

This line has to handle two call styles safely:

- **Positional**: `spark("Goblin", 15)` → `args = ("Goblin", 15)`,
  `kwargs = {}` → falls through to `args[-1]` → `15`.
- **Keyword**: `spark("Goblin", power=15)` → `args = ("Goblin",)`,
  `kwargs = {"power": 15}` → `kwargs.get("power", ...)` finds it
  directly, without ever touching `args[-1]`.

The `args[-1] if args else 0` guards against `IndexError` on an empty
`args` tuple (defensive, though not exercised by this file's own call
sites) — `dict.get(key, default)`'s `default` expression is evaluated
regardless (Python evaluates function arguments eagerly), so this
inline conditional keeps that fallback safe even when `args` is empty.

## 6. `retry_spell`'s `for`/`try`/`return` interaction

```python
for attempt in range(1, max_attempts + 1):
    try:
        return func(*args, **kwargs)
    except Exception:
        if attempt < max_attempts:
            print(...)
return f"Spell casting failed after {max_attempts} attempts"
```

- `return func(...)` **inside** the `try`, inside the `for`: the moment
  `func` succeeds (doesn't raise), `return` exits `wrapper` immediately
  — the loop never continues to a next attempt after a success.
- `except Exception:` catches *any* exception `func` might raise (a
  deliberately broad catch, appropriate here since the whole point is
  "retry regardless of *why* it failed") — but re-raises nothing, so a
  failure never propagates out of `wrapper`, only ever produces a retry
  or, eventually, the fallback string.
- The final `return ...` line is only ever reached if the `for` loop
  completes *without* an early `return` — i.e. every single attempt
  raised. This is a common, idiomatic Python pattern: a `for`/`else`
  could express the same "did the loop exit early or run to
  completion?" idea, but a `return` inside the loop combined with a
  trailing `return` after it is equally clear here since there's no
  other code between them.

## 7. `@staticmethod` vs. a regular instance method

```python
class MageGuild:
    @staticmethod
    def validate_mage_name(name: str) -> bool: ...

    def cast_spell(self, spell_name: str, power: int) -> str: ...
```

A regular method's first parameter, `self`, is filled in automatically
by Python whenever the method is called through an instance
(`mage.cast_spell(...)` really calls `MageGuild.cast_spell(mage, ...)`).
`@staticmethod` opts a method **out** of that automatic binding
entirely — `validate_mage_name` takes no implicit first argument, and
`MageGuild.validate_mage_name("Gandalf")` and
`mage.validate_mage_name("Gandalf")` behave identically, since there's
no `self` for the instance to be plugged into either way. It's the
right tool exactly when a method's logic never needs to read or write
any instance (or class) state — `validate_mage_name` only ever looks at
the `name` string it was given.
