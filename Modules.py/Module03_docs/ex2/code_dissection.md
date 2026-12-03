# Code Dissection: Position Tracker (ex2)

## Full Code
```python
import math


def get_player_pos() -> tuple[float, float, float]:
    while True:
        raw = input("Enter new coordinates as floats in format 'x,y,z': ")
        parts = raw.split(',')
        if len(parts) != 3:
            print("Invalid syntax")
            continue
        coords: list[float] = []
        valid = True
        for part in parts:
            try:
                coords.append(float(part.strip()))
            except ValueError as e:
                print(f"Error on parameter '{part.strip()}': {e}")
                valid = False
                break
        if valid:
            return (coords[0], coords[1], coords[2])


print("=== Game Coordinate System ===")

print("\nGet a first set of coordinates")
pos1 = get_player_pos()
print(f"Got a first tuple: {pos1}")
print(f"It includes: X={pos1[0]}, Y={pos1[1]}, Z={pos1[2]}")
dist1 = math.sqrt(pos1[0] ** 2 + pos1[1] ** 2 + pos1[2] ** 2)
print(f"Distance to center: {round(dist1, 4)}")

print("\nGet a second set of coordinates")
pos2 = get_player_pos()
dist2 = math.sqrt(
    (pos2[0] - pos1[0]) ** 2
    + (pos2[1] - pos1[1]) ** 2
    + (pos2[2] - pos1[2]) ** 2
)
print(f"Distance between the 2 sets of coordinates: {round(dist2, 4)}")
```

## Line-by-Line Breakdown

### `def get_player_pos() -> tuple[float, float, float]:`
The return type annotation `tuple[float, float, float]` says: this function always returns a tuple of exactly three floats. `mypy` uses this to catch type mismatches at analysis time.

### `while True:`
An infinite loop that can only exit through `return`. Every invalid input path ends with `continue` (restarting the loop) or `break` → `valid = False` (causing the inner `if valid` check to fail and also restart). The loop only escapes when all three values are valid floats.

### `raw.split(',')`
Splits the user's raw string on every comma. The result is a list of strings.
- `"1.0,2.5,3.0"` → `['1.0', '2.5', '3.0']` ✓
- `"hello world"` → `['hello world']` (len 1, not 3) → "Invalid syntax"
- `"1.0 , 2.5, 3.0"` → `['1.0 ', ' 2.5', ' 3.0']` (spaces handled by `.strip()` below)

### `float(part.strip())`
- `.strip()` removes leading/trailing whitespace, so `" 2.5"` becomes `"2.5"`.
- `float()` converts the string to a floating-point number.
- `float('abc')` raises `ValueError: could not convert string to float: 'abc'`.

### `except ValueError as e:`
`as e` binds the exception object to the name `e`. Calling `str(e)` (or using it in an f-string) gives the built-in Python error message, which already contains the offending value.

### `valid = False; break`
The `break` exits the inner `for` loop. Setting `valid = False` before breaking tells the outer `while` loop not to return — it will restart the prompt instead.

### `return (coords[0], coords[1], coords[2])`
Creates and returns an **immutable tuple**. Once returned, the caller cannot modify `pos1[0]`. This protects the coordinates from being accidentally overwritten later in the script.

### `pos1[0] ** 2`
`**` is Python's exponentiation operator. `pos1[0] ** 2` squares the x-coordinate. Tuples are accessed by integer index.

### `round(dist1, 4)`
`round(value, n)` rounds `value` to `n` decimal places. The result is still a float.

## Things to Be Ready to Explain
- Why is a tuple better than a list for storing coordinates?
- What does `str(e)` contain when a `ValueError` is raised?
- What happens if the user types `1,2` (only two values)?
- Why does `while True` not cause an infinite loop in normal usage?
