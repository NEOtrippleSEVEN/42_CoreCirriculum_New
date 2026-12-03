# Exercise 4 — Master's Tower: Build Recipe

## Goal

Build three real decorators (timing, validation, retry) that wrap
*arbitrary* functions without losing their identity, and demonstrate
`@staticmethod` alongside a decorated instance method in a small class.

## Ingredients

| Piece | Role |
|---|---|
| `@spell_timer` | Decorator (no arguments): wraps a function to print its name before running and its duration after. |
| `@power_validator(min_power)` | Decorator **factory**: takes an argument, returns the actual decorator. |
| `@retry_spell(max_attempts)` | Another decorator factory: retries on exception. |
| `functools.wraps` | Preserves the wrapped function's `__name__`/docstring/etc. on the wrapper. |
| `MageGuild.validate_mage_name` | `@staticmethod` — a method that doesn't need `self` at all. |
| `MageGuild.cast_spell` | An ordinary instance method, itself decorated with `@power_validator(min_power=10)`. |

## Step-by-step recipe

1. **`spell_timer(func)`** — a plain decorator: define `wrapper(*args,
   **kwargs)` that prints `"Casting {func.__name__}..."`, records
   `time.perf_counter()`, calls `func(*args, **kwargs)`, records the
   elapsed time, prints it formatted to 3 decimals (`f"{elapsed:.3f}"`),
   and returns the *original* result — the caller never knows timing
   logic ran at all, except for the printed side effects.

2. **`power_validator(min_power)`** — a decorator **factory**: it's a
   function that takes `min_power` and *returns* the actual decorator,
   `decorator(func)`, which in turn returns `wrapper`. Three layers
   deep: `power_validator(10)` → `decorator` → `decorator(cast_spell)` →
   `wrapper`. This extra layer is exactly what lets the decorator take
   its own argument (`min_power`) separately from the *decorated
   function's* arguments.

3. **Extract `power` generically inside `wrapper`**: both a standalone
   function (`spark(target, power)`) and a class method
   (`cast_spell(self, spell_name, power)`) can be decorated with the
   same `power_validator`, because `wrapper` doesn't hardcode a
   parameter name or position beyond "power is the last positional
   argument" (`args[-1]`), with a `kwargs.get("power", ...)` fallback
   for callers who pass it by keyword.

4. **`retry_spell(max_attempts)`** — another decorator factory: `wrapper`
   loops `for attempt in range(1, max_attempts + 1)`, calling `func`
   inside a `try`. On success, it `return`s immediately — no more
   attempts happen. On an exception, it prints a retry message *unless*
   this was the last attempt, and the loop continues. If every attempt
   raised, the loop finishes normally and the function returns the
   `"Spell casting failed after N attempts"` string.

5. **`@wraps(func)` on every wrapper**: without it, `wrapper.__name__`
   would be `"wrapper"` for every decorated function, and
   `func.__name__` inside `spell_timer`'s own body would print
   `"Casting fireball..."` correctly (since it reads the *inner*
   `func`, not the outer wrapper) — but anything inspecting the
   *decorated* function from outside (`fireball.__name__`,
   `fireball.__doc__`, debuggers, `help(fireball)`) would see generic
   wrapper metadata instead of `fireball`'s own. `@wraps` copies that
   metadata across.

6. **`MageGuild.validate_mage_name`**: `@staticmethod`, no `self`
   parameter at all — it's called as `MageGuild.validate_mage_name(...)`
   (or `instance.validate_mage_name(...)`, which works identically)
   because it doesn't need any particular instance's state.

7. **`MageGuild.cast_spell`**: an ordinary instance method (`self` as
   first parameter) with `@power_validator(min_power=10)` applied
   directly to it, right in the class body — decorating a method works
   exactly like decorating a plain function; `self` just becomes
   `args[0]`, and `power` (the method's *last* parameter) is still
   `args[-1]` from the decorator's point of view.

## Decorator stacking order, if it mattered here

None of these three decorators are stacked on the same function in this
exercise, but if they were (`@spell_timer` then `@retry_spell(3)` on one
function), the **closest** decorator to the `def` runs its wrapping
*first* — `retry_spell`'s wrapper would be what `spell_timer` actually
times (including all retries), because decorators apply bottom-up but
the resulting call chain executes outside-in.
