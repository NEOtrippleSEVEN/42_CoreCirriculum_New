# Code Dissection: Inventory Master (ex4)

## Full Code
```python
import sys

print("=== Inventory System Analysis ===")

inventory: dict[str, int] = {}

for arg in sys.argv[1:]:
    if ':' not in arg:
        print(f"Error - invalid parameter '{arg}'")
        continue
    parts = arg.split(':', 1)
    name = parts[0]
    qty_str = parts[1]
    if name in inventory:
        print(f"Redundant item '{name}' - discarding")
        continue
    try:
        qty = int(qty_str)
    except ValueError as e:
        print(f"Quantity error for '{name}': {e}")
        continue
    inventory[name] = qty

print(f"Got inventory: {inventory}")
print(f"Item list: {list(inventory.keys())}")

total = sum(inventory.values())
print(f"Total quantity of the {len(inventory)} items: {total}")

for item, qty in inventory.items():
    pct = round(qty / total * 100, 1)
    print(f"Item {item} represents {pct}%")

most_item = list(inventory.keys())[0]
least_item = list(inventory.keys())[0]
for item, qty in inventory.items():
    if qty > inventory[most_item]:
        most_item = item
    if qty < inventory[least_item]:
        least_item = item

print(
    f"Item most abundant: {most_item}"
    f" with quantity {inventory[most_item]}"
)
print(
    f"Item least abundant: {least_item}"
    f" with quantity {inventory[least_item]}"
)

inventory.update({'magic_item': 1})
print(f"Updated inventory: {inventory}")
```

## Line-by-Line Breakdown

### `inventory: dict[str, int] = {}`
An empty dictionary. The type annotation `dict[str, int]` declares that keys are strings (item names) and values are integers (quantities). Python 3.7+ guarantees that dicts maintain insertion order.

### `if ':' not in arg:`
Membership test on a string: `in` checks if the substring `':'` appears anywhere in `arg`. This catches arguments like `hello` that have no colon at all.

### `arg.split(':', 1)`
Splits `arg` at the first colon only (`maxsplit=1`).
- `"sword:1"` → `['sword', '1']`
- `"key:value"` → `['key', 'value']`
- `"a:b:c"` → `['a', 'b:c']` — colons inside the quantity are handled gracefully (the quantity string `'b:c'` will fail `int()` conversion and trigger the error path).

### `if name in inventory:`
Dictionary membership test on **keys**. In Python, `x in dict` checks keys, not values. This is O(1) thanks to the underlying hash table.

### `except ValueError as e:`
`int('value')` raises `ValueError: invalid literal for int() with base 10: 'value'`. Binding the exception to `e` and printing `{e}` gives the exact built-in error message — no need to re-construct it manually.

### `continue`
Skips the rest of the current loop iteration and jumps back to the top of the `for` loop. This is how each error path avoids reaching `inventory[name] = qty`.

### `sum(inventory.values())`
`dict.values()` returns a view of all the integer quantities. `sum()` adds them up. The view is not a list — it is a live window into the dict — but `sum()` accepts any iterable.

### `round(qty / total * 100, 1)`
`round(value, ndigits)` rounds to `ndigits` decimal places. `1/12 * 100 = 8.333...` → `round(..., 1)` → `8.3`.

### Most/least abundant with tie-breaking
```python
most_item = list(inventory.keys())[0]
...
if qty > inventory[most_item]:
    most_item = item
```
Initialise to the first item (command-line order). Use strict `>` — not `>=` — so the tracker never updates to a later item with the same quantity. The first occurrence from the command line therefore wins ties automatically.

### `inventory.update({'magic_item': 1})`
`dict.update()` merges a dictionary (or iterable of key-value pairs) into the existing dict. Existing keys would be overwritten; new keys are added. Here it simply appends `'magic_item': 1`.

## Things to Be Ready to Explain
- What is the difference between `split(':')` and `split(':', 1)`?
- Why does `name in inventory` check keys and not values?
- How does strict `>` (instead of `>=`) implement "first from command line wins" tie-breaking?
- What does `dict.values()` return — a list or something else?
