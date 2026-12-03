# Exercise 0 — Lambda Sanctum: Build Recipe

## Goal

Practice `lambda` — Python's anonymous, single-expression function
syntax — as the argument to higher-order built-ins (`sorted`, `filter`,
`map`, `max`, `min`) instead of writing throwaway `def` functions for
one-off transformations.

## Ingredients

| Piece | Role |
|---|---|
| `lambda args: expression` | A function with no name, one expression, and an implicit `return`. |
| `sorted(iterable, key=..., reverse=...)` | Returns a *new*, sorted list; `key` picks what to compare on. |
| `filter(predicate, iterable)` | Lazily yields only the items where `predicate(item)` is truthy. |
| `map(function, iterable)` | Lazily yields `function(item)` for every item. |
| `max(iterable, key=...)` / `min(iterable, key=...)` | Find the extreme *element*, using `key` to decide "biggest/smallest by what?" |

## Step-by-step recipe

1. **`artifact_sorter`**: `sorted(artifacts, key=lambda artifact:
   artifact["power"], reverse=True)`. The `lambda` here is the *key
   function* — for every artifact dict, it says "sort by this value."
   `reverse=True` flips ascending (the default) to descending, giving
   "most powerful first."

2. **`power_filter`**: `filter(lambda mage: mage["power"] >= min_power,
   mages)` keeps only mages whose `power` clears the bar. `filter`
   returns a lazy *iterator*, not a list, so it's wrapped in `list(...)`
   to match the required `-> list[dict]` return type.

3. **`spell_transformer`**: `map(lambda spell: f"* {spell} *", spells)`
   applies the same transformation to every spell name. Like `filter`,
   `map` is lazy — `list(...)` materializes it.

4. **`mage_stats`**: `max(mages, key=lambda mage: mage["power"])` finds
   the whole mage dict with the highest `power` (not just the number) —
   which is why `strongest["power"]` is read afterward, rather than
   calling `max()` on a plain list of numbers (which would need no
   `lambda` at all, missing the point of the exercise). Same idea for
   `min(...)`. The average uses `sum(map(lambda mage: mage["power"],
   mages)) / len(mages)`, rounded with `round(..., 2)`.

5. **Never write `def` for a one-line transformation**: every place
   a small "given X, compute Y" rule is needed, it's expressed inline
   as a `lambda`, right where it's used — no named helper function
   floating elsewhere in the file that's only ever called once.

## When `lambda` earns its keep, and when it doesn't

`lambda` is restricted to a single expression — no statements, no
multiple lines, no `if`/`for` blocks (only conditional *expressions*,
`a if cond else b`). That's precisely why it's a good fit for "sort key"
or "transform this value" call sites: short, throwaway, and used
exactly once, right there in the call. The moment logic needs a
docstring, multiple steps, or reuse from more than one place, a real
`def` function is the better (and often required-by-style-guide) choice
— this exercise deliberately restricts you to the narrow case where
`lambda` is actually the cleaner option.
