# Recipe: Score Cruncher (ex1)

## What You Are Cooking
A script that reads a list of game scores from the command line, discards invalid entries, stores valid ones in a list, and then computes key statistics.

## Ingredients
- `import sys`, `sys.argv` — raw command-line input
- `list` — mutable, ordered container to accumulate valid scores
- `try/except ValueError` — graceful handling of non-numeric strings
- `len()`, `sum()`, `max()`, `min()` — built-in aggregation functions

## Steps

1. **Print the header**
   Always print `=== Player Score Analytics ===` first.

2. **Create an empty list**
   `scores: list[int] = []` — this will hold only the valid integer scores.

3. **Iterate over `sys.argv[1:]`**
   Slice from index 1 to skip the script name. For each argument:
   - Try to convert it to `int`.
   - If it succeeds, append it to `scores`.
   - If it raises `ValueError` (non-numeric), print an error and move on.

4. **Check if any valid scores remain**
   - If `scores` is empty (length 0), print the usage message.
   - If scores exist, compute and print all statistics.

5. **Compute statistics**
   - Total players: `len(scores)`
   - Total score: `sum(scores)`
   - Average: `sum(scores) / len(scores)` (gives a float automatically)
   - High score: `max(scores)`
   - Low score: `min(scores)`
   - Range: `max(scores) - min(scores)`

## Key Insight
If both valid and invalid arguments are provided, you keep the valid ones and discard the invalid ones — only printing the usage message when **no** valid scores survive at all.

## Expected Behaviour
```
$ python3 ft_score_analytics.py 1500 2300 1800 2100 1950
=== Player Score Analytics ===
Scores processed: [1500, 2300, 1800, 2100, 1950]
Total players: 5
Total score: 9650
Average score: 1930.0
High score: 2300
Low score: 1500
Score range: 800

$ python3 ft_score_analytics.py ab ac
=== Player Score Analytics ===
Invalid parameter: 'ab'
Invalid parameter: 'ac'
No scores provided. Usage: python3 ft_score_analytics.py <score1> <score2> ...
```
