# Code Dissection: Score Cruncher (ex1)

## Full Code
```python
import sys

print("=== Player Score Analytics ===")

scores: list[int] = []
for arg in sys.argv[1:]:
    try:
        scores.append(int(arg))
    except ValueError:
        print(f"Invalid parameter: '{arg}'")

if len(scores) == 0:
    script = sys.argv[0]
    print(
        "No scores provided."
        f" Usage: python3 {script} <score1> <score2> ..."
    )
else:
    print(f"Scores processed: {scores}")
    print(f"Total players: {len(scores)}")
    print(f"Total score: {sum(scores)}")
    print(f"Average score: {sum(scores) / len(scores)}")
    print(f"High score: {max(scores)}")
    print(f"Low score: {min(scores)}")
    print(f"Score range: {max(scores) - min(scores)}")
```

## Line-by-Line Breakdown

### `scores: list[int] = []`
Creates an empty list with a **type hint** saying it will hold integers.
- Type hints do not enforce anything at runtime — they are documentation checked by `mypy`.
- A list is **mutable** (you can append to it) and **ordered** (items stay in insertion order).

### `for arg in sys.argv[1:]`
`sys.argv[1:]` is a **slice** — a new list containing every element from index 1 onwards. This cleanly skips the script name at index 0.

### `try: scores.append(int(arg))`
`int("1500")` succeeds and returns the integer 1500.
`int("ab")` raises `ValueError: invalid literal for int() with base 10: 'ab'`.

### `except ValueError:`
Catches only the specific error that happens when conversion fails. Any other exception (e.g. `MemoryError`) would still crash the program, which is the correct behaviour.

### Implicit string concatenation
```python
print(
    "No scores provided."
    f" Usage: python3 {script} <score1> <score2> ..."
)
```
Two adjacent string literals (one plain, one f-string) are joined at compile time into a single string — no `+` needed. The first has no `{}` so there is no need for the `f` prefix.

### `sum(scores) / len(scores)`
In Python 3, dividing two integers with `/` always produces a **float**. That is why the average prints as `1930.0` rather than `1930`.

### `max(scores) - min(scores)`
The score range is calculated inline, never stored in a variable. Both `max()` and `min()` scan the entire list, which is fine for small data.

## Things to Be Ready to Explain
- Why does average always print with a `.0` even for whole numbers?
- What is the difference between `/` and `//` division in Python?
- Why do you use `sys.argv[1:]` instead of `sys.argv[0:]`?
- What would happen if you passed `1500.5` (a float string) as an argument?
