# Exercise 3 — Code Dissection & Concept Deep Dive

## 1. `functools.reduce` — folding a list into one value

```python
reduce(OPERATIONS[operation], spells)
```

`reduce(fn, [a, b, c, d])` computes `fn(fn(fn(a, b), c), d)` — it starts
with the first two elements, combines them with `fn`, then combines
that result with the next element, and so on until the list is
exhausted. For `spells = [10, 20, 30, 40]` and `fn = operator.add`:
`((10 + 20) + 30) + 40 = 100`. This is the general-purpose "collapse a
sequence to a single value" operation — `sum()` is really just
`reduce(operator.add, ..., 0)` under the hood, conceptually.

## 2. `operator.add` / `operator.mul` — operators as callable values

```python
OPERATIONS = {"add": operator.add, "multiply": operator.mul, ...}
```

`a + b` is syntax; `reduce` needs an actual *function* it can call
repeatedly, `fn(x, y)`. `operator.add` is exactly that: a real function
equivalent to `lambda a, b: a + b`, but implemented in C and, more
importantly here, *nameable and storable* — you can put it in a dict,
pass it around, and look it up by string key, none of which you can do
with the bare `+` symbol itself. `max` and `min` are plain builtins that
already accept two positional arguments and return the larger/smaller,
so they slot into the same `Reducer` shape without needing an
`operator` module equivalent (there isn't one).

## 3. `functools.partial` — freezing arguments, left to right

```python
partial(enchantment, 50, element)
```

`base_enchantment`'s signature is `(power, element, target)`.
`partial(base_enchantment, 50, "fire")` returns a new callable
equivalent to `lambda target: base_enchantment(50, "fire", target)` —
the first two positional arguments are permanently supplied, and
whatever arguments the *new* callable is given get appended after them.
Calling `enchant["fire"]("Sword")` therefore actually runs
`base_enchantment(50, "fire", "Sword")`. `partial` objects are real,
inspectable objects (`enchant["fire"].func`, `.args`, `.keywords` all
exist) — not just syntax sugar for a lambda, though the effect is
similar for this use case.

## 4. `functools.lru_cache` — memoization as a decorator

```python
@lru_cache(maxsize=None)
def memoized_fibonacci(n: int) -> int:
    if n < 2:
        return n
    return memoized_fibonacci(n - 1) + memoized_fibonacci(n - 2)
```

Without caching, naive recursive fibonacci recomputes the same smaller
values over and over — `fib(15)` recomputes `fib(10)` many times,
`fib(5)` even more, exponential blowup. `@lru_cache` wraps
`memoized_fibonacci` in a lookup layer: every call is checked against a
dict keyed by its *arguments* (here, just `n`) before running the real
function body; on a hit, the cached result is returned immediately, no
recomputation. Crucially, this also speeds up the *recursive calls
memoized_fibonacci makes to itself* — because the name
`memoized_fibonacci` used inside the function body is the *decorated*
(cached) version, not the raw one, every recursive call benefits from
the same cache. `maxsize=None` means "never evict anything" (an
unbounded cache) — appropriate here since fibonacci inputs are small and
bounded in this demo; a real long-running service might instead pick a
finite `maxsize` to bound memory use. `.cache_info()` is a method the
decorator adds to the function object itself, reporting a
`CacheInfo(hits=, misses=, maxsize=, currsize=)` namedtuple.

## 5. `functools.singledispatch` — one name, type-based routing

```python
@singledispatch
def _cast(spell: object) -> str:
    return "Unknown spell type"

@_cast.register
def _cast_damage(spell: int) -> str:
    return f"{spell} damage"
```

`@singledispatch` turns `_cast` into a **generic function**: calling
`_cast(x)` inspects `type(x)` and looks up whether a specialized
implementation was registered for that exact type via `@_cast.register`
on another function. `@_cast.register` reads the *type annotation* of
the registered function's first parameter (`spell: int` here) to know
which type it should handle — that's why `_cast_damage`'s parameter is
annotated `int` rather than left bare; the annotation is not just
documentation here, it's load-bearing. If no registered implementation
matches the runtime type of the argument, the original `@singledispatch`
-decorated function (`_cast`) runs as the fallback — which is why
`cast(3.14)` (a `float`, never registered) returns `"Unknown spell
type"` from `_cast` itself.

## 6. Why `spell_dispatcher()` just returns `_cast`

```python
def spell_dispatcher() -> Callable[[Any], str]:
    return _cast
```

`_cast` is a module-level function, built once (with all its
`@register`ed variants attached) the moment the module is imported.
`spell_dispatcher()` doesn't need to build anything new each time it's
called — it just hands back a reference to the one, shared dispatcher.
This matches the subject's own framing: "Return the dispatcher
function" — the interesting work (registering type-specific behaviour)
already happened at decoration time, at module load; `spell_dispatcher`
is just the accessor.
