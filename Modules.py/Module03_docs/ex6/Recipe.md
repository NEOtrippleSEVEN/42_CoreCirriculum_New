# Recipe: Data Alchemist (ex6)

## What You Are Cooking
A script that transforms a mixed-case player list using list and dictionary comprehensions, generates random scores, and filters for high performers — all in a compact, readable style.

## Ingredients
- `import random`, `random.randint()` — generate scores
- List comprehension `[expr for item in iterable if condition]` — transform and filter lists
- Dict comprehension `{key: value for item in iterable if condition}` — build and filter dicts
- `sum()`, `len()`, `round()`, `print()` — aggregation and output

## Steps

1. **Define the initial mixed-case player list**
   A plain list of strings where some names start with a capital letter and others do not.

2. **Capitalise all names — list comprehension**
   `[name.capitalize() for name in players]`
   Applies `.capitalize()` to every name, producing a new list where every name starts with an uppercase letter. The original list is unchanged.

3. **Filter already-capitalised names — list comprehension with condition**
   `[name for name in players if name[0].isupper()]`
   Keeps only the names from the *original* list whose first character is already uppercase.

4. **Build a score dictionary — dict comprehension**
   `{name: random.randint(1, 1000) for name in all_cap}`
   Maps each name from the fully-capitalised list to a randomly generated integer score.

5. **Compute the average**
   `round(sum(score_dict.values()) / len(score_dict), 2)`
   Average of all scores, rounded to 2 decimal places.

6. **Filter high scores — dict comprehension with condition**
   `{name: score for name, score in score_dict.items() if score > avg}`
   Iterates over the score dict and keeps only entries where the score strictly exceeds the average.

## Key Insight
Comprehensions are not just shorter — they express **what** you want (transform this collection, keep items matching this condition) rather than **how** to do it (create empty list, loop, append…). Each comprehension produces a brand-new object and never modifies the source.

## Warning
Each comprehension should fit on a single line unless it exceeds 80 characters. When it does exceed 80 characters, split it across lines but keep it readable.

## Expected Behaviour
```
$ python3 ft_data_alchemist.py
=== Game Data Alchemist ===

Initial list of players: ['Alice', 'bob', 'Charlie', 'dylan', 'Emma', 'Gregory', 'john', 'kevin', 'Liam']
New list with all names capitalized: ['Alice', 'Bob', 'Charlie', 'Dylan', 'Emma', 'Gregory', 'John', 'Kevin', 'Liam']
New list of capitalized names only: ['Alice', 'Charlie', 'Emma', 'Gregory', 'Liam']
Score dict: {'Alice': 263, 'Bob': 666, ...}
Score average is 410.11
High scores: {'Bob': 666, 'Charlie': 907, ...}
```
