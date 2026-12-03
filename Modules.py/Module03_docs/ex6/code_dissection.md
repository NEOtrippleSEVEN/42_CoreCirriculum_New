# Code Dissection: Data Alchemist (ex6)

## Full Code
```python
import random

print("=== Game Data Alchemist ===")

players: list[str] = [
    'Alice', 'bob', 'Charlie', 'dylan', 'Emma',
    'Gregory', 'john', 'kevin', 'Liam'
]
print(f"\nInitial list of players: {players}")

all_cap: list[str] = [name.capitalize() for name in players]
print(f"New list with all names capitalized: {all_cap}")

already_cap: list[str] = [name for name in players if name[0].isupper()]
print(f"New list of capitalized names only: {already_cap}")

score_dict: dict[str, int] = {
    name: random.randint(1, 1000) for name in all_cap
}
print(f"Score dict: {score_dict}")

avg = round(sum(score_dict.values()) / len(score_dict), 2)
print(f"Score average is {avg}")

high_scores: dict[str, int] = {
    name: score for name, score in score_dict.items() if score > avg
}
print(f"High scores: {high_scores}")
```

## Line-by-Line Breakdown

### `[name.capitalize() for name in players]`
A **list comprehension**: `[expression for variable in iterable]`.
- Iterates through every element of `players`.
- Applies `.capitalize()` to each: makes the first character uppercase and all others lowercase.
- Produces a brand-new list; `players` is not modified.
- `'bob'.capitalize()` → `'Bob'`. `'Alice'.capitalize()` → `'Alice'` (already correct).

### `[name for name in players if name[0].isupper()]`
A **filtered list comprehension**: `[expression for variable in iterable if condition]`.
- Only includes `name` in the result when `name[0].isupper()` is `True`.
- `name[0]` is the first character of the string.
- `.isupper()` returns `True` if that character is an uppercase letter.
- Result: names from the *original* mixed list that were already capitalised.

### `{name: random.randint(1, 1000) for name in all_cap}`
A **dict comprehension**: `{key_expr: value_expr for variable in iterable}`.
- Iterates through `all_cap` (the fully-capitalised names).
- For each name, generates a random integer in `[1, 1000]` as the score.
- Produces a `dict[str, int]`.
- Note: this is split across two lines because the single-line form would exceed 80 characters.

### `sum(score_dict.values()) / len(score_dict)`
- `score_dict.values()` — a view of all integer scores (not a list, but iterable).
- `sum()` adds them all.
- Dividing two integers with `/` in Python 3 always yields a `float`.
- `round(..., 2)` rounds to 2 decimal places.

### `{name: score for name, score in score_dict.items() if score > avg}`
A **filtered dict comprehension**.
- `score_dict.items()` yields `(key, value)` tuples; `name, score` unpacks each tuple.
- The `if score > avg` condition filters out entries at or below average.
- Uses strict `>` — a score exactly equal to the average is not considered "high".

### Why comprehensions over loops?
A `for` loop approach:
```python
high_scores = {}
for name, score in score_dict.items():
    if score > avg:
        high_scores[name] = score
```
Both are equivalent in result. Comprehensions are preferred when the intent is a pure transformation or filter with no side effects, because they make the **what** obvious at a glance.

### `.capitalize()` vs other methods
| Method | Input | Output |
|---|---|---|
| `.capitalize()` | `'jOHN'` | `'John'` |
| `.title()` | `'jOHN doe'` | `'John Doe'` |
| `.upper()` | `'john'` | `'JOHN'` |
| `.lower()` | `'JOHN'` | `'john'` |

`.capitalize()` is correct here: it handles single-word names and forces all non-first characters to lowercase.

## Things to Be Ready to Explain
- What is the difference between `.capitalize()` and `.title()`?
- Why does `already_cap` use the *original* `players` list and not `all_cap`?
- Why is `score_dict` built from `all_cap` and not from `players`?
- What does `score_dict.items()` return, and how does tuple unpacking work with it?
- Why does `score > avg` use strict `>` and not `>=`?
