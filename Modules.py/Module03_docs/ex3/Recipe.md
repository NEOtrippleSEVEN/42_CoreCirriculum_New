# Recipe: Achievement Hunter (ex3)

## What You Are Cooking
A script that randomly generates achievement sets for four players and then uses set operations (union, intersection, difference) to analyse what each player has, shares, or is missing.

## Ingredients
- `import random`, `random.randint()`, `random.sample()` — controlled random selection
- `set()` — unordered collection of **unique** elements
- `set.union()` — combine sets (all distinct elements)
- `set.intersection()` — find common elements across sets
- `set.difference()` — find elements in one set but not another
- `len()`, `print()`

## Steps

1. **Define the master achievement list**
   A fixed `list` of all possible achievements. Using a list (not a set) preserves a consistent order for `random.sample()`.

2. **Define `gen_player_achievements()`**
   - Pick a random count with `random.randint(5, 10)` — a range large enough to guarantee overlap between players.
   - Use `random.sample(ALL_ACHIEVEMENTS, count)` to pick that many **unique** achievements from the list.
   - Convert to a `set` and return it.

3. **Generate sets for all four players**
   Loop through `['Alice', 'Bob', 'Charlie', 'Dylan']` and call `gen_player_achievements()` for each. Store results in a dict keyed by player name.

4. **Find all distinct achievements (union)**
   Start with an empty set. Repeatedly union it with each player's set. The result contains every achievement that at least one player has.

5. **Find common achievements (intersection)**
   Start with the full set of all achievements. Repeatedly intersect it with each player's set. What remains is only what every single player has.

6. **Find exclusive achievements (difference)**
   For each player, union all *other* players' sets, then compute the difference with the current player's set. What remains is exclusively theirs.

7. **Find missing achievements (difference)**
   For each player, compute `full_set.difference(player_set)`. This includes achievements that nobody got (like 'Hidden Path Finder' in example runs).

## Key Insight
Sets automatically deduplicate — adding an element that already exists has no effect. This makes sets the natural data structure for tracking "has player X unlocked achievement Y?" without needing to check for duplicates manually.

## Expected Behaviour
```
=== Achievement Tracker System ===
Player Alice: {'Crafting Genius', 'Untouchable', ...}
Player Bob: {'Strategist', 'Untouchable', ...}
...
All distinct achievements: {'Crafting Genius', 'Strategist', ...}
Common achievements: {'Untouchable'}
Only Alice has: set()
Only Bob has: set()
...
Alice is missing: {'Hidden Path Finder', ...}
```
