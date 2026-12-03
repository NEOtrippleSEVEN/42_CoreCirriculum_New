# Exercise 0 — Code Dissection & Concept Deep Dive

## 1. Anatomy of `lambda`

```python
lambda artifact: artifact["power"]
```

Read as: "a function of one parameter, `artifact`, whose return value
*is* the expression `artifact["power"]`." There is no `return` keyword —
in a `lambda`, the single expression after the `:` is implicitly
returned. This is completely equivalent to:

```python
def _get_power(artifact):
    return artifact["power"]
```

except it has no name (it's *anonymous* — hence "lambda expression"
rather than "lambda statement": it's a value, usable directly as an
argument, not a named definition that adds a name to the enclosing
scope).

## 2. `key=` functions: comparing by a derived value, not the object itself

```python
sorted(artifacts, key=lambda artifact: artifact["power"], reverse=True)
```

`sorted()` (and `max`/`min`) don't compare `artifact` dicts directly —
Python dicts aren't even orderable with `<`. Instead, `key` is called
*once per element*, up front, producing a list of "sort keys" (here,
just the power numbers), and the actual sort/compare happens on those
derived values while `sorted()` keeps track of which original element
each key came from. This is why `key=lambda artifact: artifact["power"]`
works even though you could never write `artifact1 < artifact2`
directly — the comparison never touches the dicts themselves.

## 3. `filter()` and `map()` are lazy iterators, not lists

```python
filter(lambda mage: mage["power"] >= min_power, mages)
map(lambda spell: f"* {spell} *", spells)
```

Both `filter` and `map` return **iterator** objects immediately, without
doing any work yet — the predicate/function is only actually called as
each element is pulled out, one at a time, by whatever consumes the
iterator. This is why both call sites in this file are wrapped in
`list(...)`: the function signatures require returning an actual
`list`, so the lazy iterator has to be *fully consumed* into a concrete
list before returning. If the result were only ever going to be looped
over once, the bare `filter(...)`/`map(...)` object could be used
directly without ever materializing a list — but a function that
promises `-> list[...]` in its signature has to deliver a real list.

## 4. `max`/`min` with `key=` return the *original element*, not the key

```python
strongest = max(mages, key=lambda mage: mage["power"])
...
strongest["power"]
```

A common mistake is expecting `max(mages, key=...)` to return the
*key value* (92) — it doesn't. It returns the *element* from `mages`
that produced the largest key (the whole `{"name": "Alex", "power": 92,
...}` dict). The power number is then read back out of that dict
(`strongest["power"]`) in a second step. This distinction is exactly
why the exercise phrases it as "use lambdas with `max()`, `min()` to
find... the most powerful mage's power level" rather than "find the
maximum power" — the natural way to write it goes through the whole
mage object.

## 5. `round(x, 2)` — banker's rounding, briefly

```python
round(total_power / len(mages), 2)
```

`round()`'s second argument is the number of decimal places to keep.
One subtlety worth knowing: Python's `round()` uses "round half to
even" (banker's rounding) for values exactly halfway between two
roundable numbers (e.g. `round(2.5)` gives `2`, not `3`) — this rarely
matters for a computed average like this one (it's essentially never
going to land on an exact `.xx5` boundary), but it's a difference from
the "always round .5 up" rule taught in school arithmetic, and worth
knowing before it surprises you in a test assertion.

## 6. Type aliases (`Artifact = dict[str, Any]`) for readability

```python
Artifact = dict[str, Any]
Mage = dict[str, Any]

def artifact_sorter(artifacts: list[Artifact]) -> list[Artifact]: ...
```

`Artifact` and `Mage` are plain variable assignments at module level —
Python doesn't have a dedicated "type alias" keyword requirement here;
any name bound to a type expression can be used as a type hint
elsewhere. Writing `list[Artifact]` instead of `list[dict[str, Any]]`
in every signature communicates *intent* ("this is specifically a list
of artifact-shaped dicts") without pretending there's a distinct runtime
type — both `Artifact` and `Mage` really are just `dict[str, Any]`
underneath, but the *names* make the function signatures self-documenting.
