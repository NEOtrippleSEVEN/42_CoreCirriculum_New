# Exercise 1 — Higher Realm: Build Recipe

## Goal

Write functions that *receive* other functions as arguments, and
functions that *return* new functions built out of the ones they were
given — the two defining behaviours of "functions as first-class
citizens" and of **higher-order functions**.

## Ingredients

| Piece | Role |
|---|---|
| `Spell = Callable[[str, int], str]` | Type alias for "any function shaped like `(target, power) -> str`" — the shared contract every spell follows. |
| `spell_combiner` | Takes two spells, returns one new function that runs both. |
| `power_amplifier` | Takes a spell + a number, returns a new spell that scales `power` before calling the original. |
| `conditional_caster` | Takes a predicate + a spell, returns a new spell that's a no-op unless the predicate passes. |
| `spell_sequence` | Takes a *list* of spells, returns one function that runs all of them in order. |

## Step-by-step recipe

1. **Name the shared contract as a type alias**: every spell has the
   same shape, `(target: str, power: int) -> str`. Writing
   `Spell = Callable[[str, int], str]` once, then using `Spell`
   everywhere, means every function signature in this file documents
   "this parameter/return value is a spell" instead of repeating the
   raw `Callable[...]` expression four times.

2. **`spell_combiner(spell1, spell2)`**: define an inner function,
   `combined(target, power)`, that calls *both* `spell1(target, power)`
   and `spell2(target, power)` and returns their results as a tuple.
   Return `combined` itself — not its result — so the caller decides
   when (and with what arguments) to actually run it.

3. **`power_amplifier(base_spell, multiplier)`**: define
   `amplified(target, power)` that calls `base_spell(target, power *
   multiplier)` — the *only* difference from calling `base_spell`
   directly is that the power value gets scaled first. Note `amplified`
   has exactly the same signature as `base_spell` (the subject calls
   this out explicitly: "Returns a function with the same signature as
   the original spell") — which is what makes an amplified spell
   usable anywhere an ordinary spell is expected.

4. **`conditional_caster(condition, spell)`**: define `guarded(target,
   power)` that first calls `condition(target, power)` — a predicate
   with the *same* argument shape as a spell, just returning `bool`
   instead of `str` — and only calls `spell(target, power)` if that
   passed; otherwise it returns the literal string `"Spell fizzled"`.

5. **`spell_sequence(spells)`**: define `cast_all(target, power)` that
   runs a list comprehension, `[spell(target, power) for spell in
   spells]`, calling every spell in the list with the same two
   arguments and collecting every result into one list.

6. **Every "outer" function returns its inner function *unc­alled*.**
   This is the crux of the whole exercise: `spell_combiner(fireball,
   heal)` does not run `fireball` or `heal` at all — it returns a brand
   new callable, `combined`, that will run them *later*, whenever
   someone calls `combined(target, power)`.

## Why an inner `def` here, when ex0 forbade `def` entirely?

Ex0's ban on `def` was specifically about *simple, one-time*
transformations, where a `lambda` genuinely says the same thing more
concisely. Here, each returned function needs a **name it can be
called by later** (the outer function returns it, so the caller binds
it to a variable and calls it repeatedly) and, in `spell_sequence`'s
case, a full statement (a list comprehension) rather than a single bare
expression — both are outside what a `lambda` can express cleanly, so a
real `def` is the right tool.
