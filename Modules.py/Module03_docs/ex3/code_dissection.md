# Code Dissection: Achievement Hunter (ex3)

## Full Code
```python
import random

ALL_ACHIEVEMENTS: list[str] = [
    'Crafting Genius', 'Strategist', 'World Savior', 'Speed Runner',
    'Survivor', 'Master Explorer', 'Treasure Hunter', 'Unstoppable',
    'Hidden Path Finder', 'First Steps', 'Collector Supreme',
    'Untouchable', 'Boss Slayer', 'Sharp Mind'
]

PLAYERS: list[str] = ['Alice', 'Bob', 'Charlie', 'Dylan']


def gen_player_achievements() -> set[str]:
    count = random.randint(5, 10)
    return set(random.sample(ALL_ACHIEVEMENTS, count))


print("=== Achievement Tracker System ===")

player_achievements: dict[str, set[str]] = {}
for player in PLAYERS:
    player_achievements[player] = gen_player_achievements()
    print(f"Player {player}: {player_achievements[player]}")

all_distinct: set[str] = set()
for achievements in player_achievements.values():
    all_distinct = all_distinct.union(achievements)
print(f"\nAll distinct achievements: {all_distinct}")

common: set[str] = set(ALL_ACHIEVEMENTS)
for achievements in player_achievements.values():
    common = common.intersection(achievements)
print(f"\nCommon achievements: {common}")
print()

for player, achievements in player_achievements.items():
    others: set[str] = set()
    for other, other_ach in player_achievements.items():
        if other != player:
            others = others.union(other_ach)
    exclusive = achievements.difference(others)
    print(f"Only {player} has: {exclusive}")
print()

full_set: set[str] = set(ALL_ACHIEVEMENTS)
for player, achievements in player_achievements.items():
    missing = full_set.difference(achievements)
    print(f"{player} is missing: {missing}")
```

## Line-by-Line Breakdown

### `ALL_ACHIEVEMENTS: list[str] = [...]`
A module-level constant (uppercase name by convention). It is a `list`, not a `set`, because `random.sample()` requires a sequence with a defined order.

### `random.randint(5, 10)`
Returns a random integer between 5 and 10 **inclusive** on both ends. The range is chosen wide enough that player sets overlap, making intersection results non-empty most of the time.

### `random.sample(ALL_ACHIEVEMENTS, count)`
Returns a new list of `count` **unique** elements chosen randomly from `ALL_ACHIEVEMENTS`. Unlike `random.choice()` (which picks one item and can repeat), `sample()` never picks the same item twice in one call.

### `set(random.sample(...))`
Wraps the result in `set()`, converting the list to an unordered collection of unique elements. A set has O(1) membership testing — much faster than a list for "does this achievement exist?" queries.

### `player_achievements: dict[str, set[str]] = {}`
A dictionary mapping player names (str) to their achievement sets (set[str]). Insertion order is preserved in Python 3.7+, so players always print in the order they were added.

### Union — all distinct achievements
```python
all_distinct: set[str] = set()
for achievements in player_achievements.values():
    all_distinct = all_distinct.union(achievements)
```
Start with an empty set and progressively add every player's achievements. `union()` returns a new set — it does not modify in place.

### Intersection — common achievements
```python
common: set[str] = set(ALL_ACHIEVEMENTS)
for achievements in player_achievements.values():
    common = common.intersection(achievements)
```
Start with the full set and progressively narrow it down. After all four intersections, only achievements that every player has will remain. Starting from `ALL_ACHIEVEMENTS` (rather than the first player's set) handles edge cases cleanly.

### Exclusive achievements (difference)
```python
others: set[str] = set()
for other, other_ach in player_achievements.items():
    if other != player:
        others = others.union(other_ach)
exclusive = achievements.difference(others)
```
Build a set of everything all *other* players combined have. Then `difference()` gives what this player has that is not in `others`.

### Missing achievements (difference)
```python
missing = full_set.difference(achievements)
```
`full_set` is `set(ALL_ACHIEVEMENTS)` — the complete pool including achievements nobody earned (like 'Hidden Path Finder'). Missing = full pool minus what the player already has.

### Why does Python print an empty set as `set()`?
Because `{}` is already reserved for an empty **dictionary**. Python prints empty sets as `set()` to avoid the ambiguity.

## Things to Be Ready to Explain
- What is the difference between `random.sample()` and `random.choice()`?
- Why does Python print an empty set as `set()` and not `{}`?
- Why do you initialise `common` from `ALL_ACHIEVEMENTS` instead of the first player's set?
- What is the time complexity of the `in` operator for sets vs. lists?
