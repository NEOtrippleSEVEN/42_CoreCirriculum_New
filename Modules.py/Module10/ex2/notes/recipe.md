# Exercise 2 — Memory Depths: Build Recipe

## Goal

Give a function *private, persistent memory* — state that survives
between calls, is invisible from outside, and (crucially) is
independent per "instance" of the closure — without a class and without
a single global variable.

## Ingredients

| Piece | Role |
|---|---|
| An *enclosing* function's local variable | The state to be remembered (`count`, `total`, `storage`). |
| An *inner* function, defined and returned by the enclosing one | The closure — it "closes over" the enclosing variable. |
| `nonlocal` | Required only when the inner function **reassigns** the enclosing variable (`count += 1` is a reassignment: `count = count + 1`). |

## Step-by-step recipe

1. **`mage_counter()`**: declare `count = 0` in the outer function, then
   define `counter()` inside it that does `nonlocal count; count += 1;
   return count`, and `return counter` (the function, uncalled). Every
   call to `mage_counter()` creates a **brand-new** `count` variable and
   a **brand-new** `counter` function bound to it — that's why
   `counter_a` and `counter_b` count independently.

2. **`spell_accumulator(initial_power)`**: same shape, but the state
   starts from a parameter instead of a literal `0`: `total =
   initial_power`, then `accumulate(amount)` does `nonlocal total;
   total += amount; return total`.

3. **`enchantment_factory(enchantment_type)`**: the closure here never
   *mutates* the captured variable — `enchant(item_name)` just *reads*
   `enchantment_type` to build a string (`f"{enchantment_type}
   {item_name}"`). Because there's no reassignment, `nonlocal` is not
   needed — plain closures can always *read* an enclosing variable;
   `nonlocal` is specifically the keyword for *writing* to one.

4. **`memory_vault()`**: instead of returning one function, return a
   `dict` of two functions (`store`, `recall`) that both close over the
   *same* `storage` dict. `store` does `storage[key] = value` (mutating
   the dict's *contents*, not rebinding the name `storage` itself — so,
   again, no `nonlocal` needed) and `recall` does
   `storage.get(key, "Memory not found")`.

5. **Never expose `storage` (or `count`, or `total`) directly.** There
   is no public way to reach into `mage_counter()`'s `count` except by
   calling the `counter` function it returned. This is the "closures
   give you private state" pitch made concrete: it's not access-control
   syntax (Python doesn't really have that) — it's simply that `count`
   only exists inside `mage_counter`'s local scope, and the only thing
   escaping that scope is `counter`, which knows how to touch `count`
   but never hands it out raw.

## `nonlocal` vs. the forbidden `global`

The module forbids `global` ("embrace functional purity when possible")
but explicitly authorizes `nonlocal`. The difference: `global` reaches
all the way up to *module-level* state — shared, mutable, and visible
to every function in the file, which is exactly the kind of
action-at-a-distance functional style tries to avoid. `nonlocal` reaches
up exactly *one* level, to the nearest enclosing function's scope —
state that is still private to that one closure "family" (one call to
the outer function = one isolated bundle of state), never shared module-
wide. That's why `mage_counter()` called twice gives two independent
counters instead of one counter shared by everyone who calls it.
