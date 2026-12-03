# Recipe: Stream Wizard (ex5)

## What You Are Cooking
A script that demonstrates Python generators: an endless event stream that produces tuples on demand, and a consuming generator that drains a list one random element at a time.

## Ingredients
- `import random`, `random.choice()`, `random.randint()` — random selection
- `import typing`, `typing.Generator` — type hint for generator functions
- `yield` keyword — what makes a function a generator
- `next()` — manually pull the next value from a generator
- `range()`, `len()` — iteration helpers

## Steps

1. **Define `gen_event()` — the endless generator**
   - Define fixed lists of player names and actions inside the function.
   - Use `while True:` to loop forever.
   - `yield (random.choice(players), random.choice(actions))` — produces one `(name, action)` tuple each time `next()` is called.
   - The function never `return`s, so it is truly infinite.

2. **Create the generator object and loop 1 000 times**
   - `gen = gen_event()` creates the generator object (does not run the function yet).
   - Loop with `for i in range(1000):` and call `next(gen)` each iteration to pull one event.
   - Print `Event {i}: Player {name} did action {action}`.

3. **Build a list of 10 events**
   - Use a list comprehension: `[next(gen) for _ in range(10)]`.
   - The same `gen` object continues from where it left off after the 1 000 loop.
   - Print the full list.

4. **Define `consume_event()` — the draining generator**
   - Takes a `list[tuple[str, str]]` by reference.
   - `while events:` loops as long as the list is non-empty.
   - Pick a random index, `pop()` that element (removes it from the list and returns it).
   - `yield` the popped element.

5. **Use `consume_event()` in a `for … in` loop**
   - Each iteration yields one event and removes it from `events_list`.
   - After the yield, print the event and the remaining list (which has already been modified by `pop()`).

## Key Insight
A generator function contains `yield`. Calling it does not execute the body — it returns a **generator object**. The body runs only when `next()` is called on that object, pausing at each `yield` and resuming from there on the next call. This is Python's way of producing values lazily without storing everything in memory.

## Expected Behaviour
```
=== Game Data Stream Processor ===
Event 0: Player bob did action run
Event 1: Player alice did action eat
...
Event 999: Player alice did action move
Built list of 10 events: [('charlie', 'move'), ('dylan', 'grab'), ...]
Got event from list: ('charlie', 'move')
Remains in list: [('dylan', 'grab'), ...]
...
Remains in list: []
```
