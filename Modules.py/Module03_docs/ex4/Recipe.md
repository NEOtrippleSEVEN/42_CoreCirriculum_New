# Recipe: Inventory Master (ex4)

## What You Are Cooking
A script that parses `item:quantity` pairs from the command line into a dictionary, validates and filters them, then computes inventory statistics and adds a new item.

## Ingredients
- `import sys`, `sys.argv` — command-line arguments
- `dict` — key-value store mapping item names to integer quantities
- `len()`, `sum()`, `list()`, `round()`, `print()` — built-ins
- `dict.keys()`, `dict.values()`, `dict.update()` — dict methods
- `str.split()`, `int()` — string parsing

## Steps

1. **Start with an empty dict**
   `inventory: dict[str, int] = {}` — quantities are stored as `int`, not strings, so arithmetic works later.

2. **Iterate through `sys.argv[1:]`**
   For each argument:
   - If no `:` in the argument → "Error - invalid parameter" and skip.
   - Split on `:` with `maxsplit=1` → `['name', 'quantity']`.
   - If the name is already a key in the dict → "Redundant item" warning and skip.
   - Try `int(qty_str)` → if it fails → "Quantity error" with the exception message and skip.
   - Otherwise store `inventory[name] = qty`.

3. **Display the inventory**
   Print the raw dict, then `list(inventory.keys())` for the item list.

4. **Compute the total quantity**
   `sum(inventory.values())` adds all the integer values.

5. **Print percentage per item**
   `round(qty / total * 100, 1)` gives one decimal place.

6. **Find most and least abundant items**
   Start both trackers at the first key. Loop through all items and update if a strictly higher (or lower) quantity is found. Ties go to the first occurrence from the command line (because `>` / `<` don't update on equal values).

7. **Add a new item**
   `inventory.update({'magic_item': 1})` merges a new key-value pair into the existing dict.

## Key Insight
`split(':', 1)` uses `maxsplit=1` so that an item name like `weird:name:5` would produce `['weird', 'name:5']`. Without the 1, names containing colons would split into more than two parts.

## Expected Behaviour
```
$ python3 ft_inventory_system.py sword:1 potion:5 shield:2 armor:3 helmet:1 sword:2 hello key:value
=== Inventory System Analysis ===
Redundant item 'sword' - discarding
Error - invalid parameter 'hello'
Quantity error for 'key': invalid literal for int() with base 10: 'value'
Got inventory: {'sword': 1, 'potion': 5, 'shield': 2, 'armor': 3, 'helmet': 1}
Item list: ['sword', 'potion', 'shield', 'armor', 'helmet']
Total quantity of the 5 items: 12
Item sword represents 8.3%
Item potion represents 41.7%
...
Item most abundant: potion with quantity 5
Item least abundant: sword with quantity 1
Updated inventory: {'sword': 1, 'potion': 5, ..., 'magic_item': 1}
```
