# Code Dissection: Stream Wizard (ex5)

## Full Code
```python
import random
import typing


def gen_event() -> typing.Generator[tuple[str, str], None, None]:
    players: list[str] = ['alice', 'bob', 'charlie', 'dylan']
    actions: list[str] = [
        'run', 'eat', 'sleep', 'grab', 'move',
        'climb', 'swim', 'use', 'release'
    ]
    while True:
        yield (random.choice(players), random.choice(actions))


def consume_event(
    events: list[tuple[str, str]]
) -> typing.Generator[tuple[str, str], None, None]:
    while events:
        idx = random.randint(0, len(events) - 1)
        event = events.pop(idx)
        yield event


print("=== Game Data Stream Processor ===")

gen = gen_event()
for i in range(1000):
    name, action = next(gen)
    print(f"Event {i}: Player {name} did action {action}")

events_list: list[tuple[str, str]] = [next(gen) for _ in range(10)]
print(f"Built list of 10 events: {events_list}")

for event in consume_event(events_list):
    print(f"Got event from list: {event}")
    print(f"Remains in list: {events_list}")
```

## Line-by-Line Breakdown

### `typing.Generator[tuple[str, str], None, None]`
The three type parameters of `Generator` are:
1. **YieldType** — the type produced by each `yield` (`tuple[str, str]` here)
2. **SendType** — the type that can be sent *into* the generator via `.send()`; `None` means this generator does not accept sent values
3. **ReturnType** — the type returned when the generator is exhausted; `None` means it never returns a final value (or is endless)

### `while True: yield`
This is the core of an **endless generator**. Every time the caller requests a value via `next()`, execution resumes after the previous `yield`, picks new random values, and yields again. Memory usage stays constant — it never accumulates a list of 1 000 tuples.

### `gen = gen_event()`
Calling a generator function returns a **generator object**. The body of `gen_event` does not execute at all at this point. It will only start running on the first call to `next(gen)`.

### `name, action = next(gen)`
`next(gen)` runs the generator until the next `yield` and returns the yielded value. The returned tuple `(name, action)` is immediately **unpacked** into two variables.

### `[next(gen) for _ in range(10)]`
A list comprehension that calls `next(gen)` ten more times. The underscore `_` is a conventional name for a loop variable whose value is intentionally unused. The same `gen` object continues from event 1 000 — it remembers its state.

### `def consume_event(events: list[tuple[str, str]]) -> ...`
The parameter `events` is a **reference** to the same list object as `events_list` in the caller. When the generator calls `events.pop(idx)`, it modifies the original list in place. After each `yield`, the for loop in the caller can print the now-shorter `events_list`.

### `events.pop(idx)`
`list.pop(index)` removes the element at `index` and returns it. It modifies the list in place. This is different from `list.remove(value)`, which searches by value.

### `while events:`
An implicit boolean check. A non-empty list is truthy; an empty list is falsy. The generator stops naturally when the list is empty, so the `for … in consume_event(...)` loop terminates without any explicit `StopIteration` handling.

### Why `events_list` stays in sync with the generator's view
Because Python passes lists by reference (not by copy), `events` inside `consume_event` and `events_list` in the main script are the same object in memory. Every `pop()` inside the generator instantly changes what the main script sees when it prints `Remains in list: {events_list}`.

## Things to Be Ready to Explain
- What is the difference between a regular function and a generator function?
- What happens when you call `gen_event()` — does the body run immediately?
- What do the three type parameters of `typing.Generator` mean?
- Why does `events_list` shrink in the main script even though the pop happens inside `consume_event`?
