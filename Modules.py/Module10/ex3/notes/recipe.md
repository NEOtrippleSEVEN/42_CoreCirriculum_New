# Exercise 3 — Ancient Library: Build Recipe

## Goal

Tour four of `functools`'s best-known tools — `reduce`, `partial`,
`lru_cache`, and `singledispatch` — each solving a different kind of
"do this generically, without hand-writing the boilerplate" problem.

## Ingredients

| Piece | Role |
|---|---|
| `functools.reduce(fn, iterable)` | Collapse a list down to one value by repeatedly applying a two-argument function. |
| `operator.add`, `operator.mul` | Function versions of `+` and `*` — usable wherever a *callable* is required instead of an operator symbol. |
| `functools.partial(fn, *fixed_args)` | "Freeze" some of a function's arguments, producing a new, shorter-signature callable. |
| `functools.lru_cache(...)` | Decorator that memoizes a function's results by its arguments. |
| `functools.singledispatch` | Decorator that lets one function name dispatch to different implementations based on the *type* of its first argument. |

## Step-by-step recipe

1. **`spell_reducer(spells, operation)`**: build a lookup table,
   `OPERATIONS = {"add": operator.add, "multiply": operator.mul, "max":
   max, "min": min}`, mapping the four allowed operation *names* to the
   actual two-argument *functions* that implement them. Then:
   `reduce(OPERATIONS[operation], spells)` folds the whole list down to
   one number, feeding `reduce` the right binary function for whichever
   operation string was requested. Guard the two edge cases explicitly:
   `if not spells: return 0` (an empty list has no meaningful reduction)
   and `if operation not in OPERATIONS: raise ValueError(...)` (an
   unknown operation string is a programming error, not a silent
   no-op).

2. **`partial_enchanter(enchantment)`**: `base_enchantment`'s signature
   is `(power, element, target) -> str` — three positional arguments.
   `partial(enchantment, 50, element)` returns a new callable that
   already has `power=50` and `element=<whichever>` baked in, leaving
   only `target` to be supplied later. Looping over
   `["fire", "ice", "lightning"]` and building one `partial(...)` per
   element produces the "3 specialized versions" the subject asks for,
   collected into a `dict[str, Callable[[str], str]]` keyed by element
   name.

3. **`memoized_fibonacci(n)`**: implement fibonacci the ordinary
   recursive way — `memoized_fibonacci(n - 1) +
   memoized_fibonacci(n - 2)`, base case `n < 2` — but decorate the
   whole function with `@lru_cache(maxsize=None)`. The decorator
   transparently remembers every `(n) -> result` pair it computes, so
   repeated calls (including the *recursive* calls the function makes
   to itself) with the same `n` are served from cache instead of
   recomputed. `memoized_fibonacci.cache_info()` reports hits/misses,
   confirming the cache is actually being used.

4. **`spell_dispatcher()`**: define one function, `_cast`, decorated
   `@singledispatch` — this becomes the **fallback** implementation
   (`"Unknown spell type"`), triggered whenever the first argument's
   type doesn't match anything more specific. Then register
   type-specific overrides with `@_cast.register`: one for `int`
   (`"{spell} damage"`), one for `str` (echo the enchantment name), one
   for `list` (`"{len(spell)} spells"`). `spell_dispatcher()` itself
   just returns `_cast` — calling the returned function with different
   argument types automatically routes to the matching registered
   implementation.

## Why a lookup dict instead of an `if`/`elif` chain for `spell_reducer`?

```python
OPERATIONS = {"add": operator.add, "multiply": operator.mul, "max": max, "min": min}
return reduce(OPERATIONS[operation], spells)
```

vs. writing `if operation == "add": return reduce(operator.add, spells)
elif operation == "multiply": ...`. The dict version is one line
shorter per operation added later, and it makes the *set of valid
operations* a single, inspectable data structure (`OPERATIONS.keys()`)
rather than something implicit in a chain of `elif`s scattered through
the function body.
