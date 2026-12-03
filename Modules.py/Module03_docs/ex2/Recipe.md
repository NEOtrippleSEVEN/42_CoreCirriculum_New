# Recipe: Position Tracker (ex2)

## What You Are Cooking
A script that asks the user for two 3D positions as tuples, then calculates the Euclidean distance from the first position to the origin and the distance between the two positions.

## Ingredients
- `import math`, `math.sqrt()` — square root for the distance formula
- `tuple` — immutable, ordered container for the 3 coordinates
- `input()` — read a line of text from the user
- `round()` — control decimal places in the output
- `try/except ValueError` — handle non-numeric coordinate values
- A `while True` loop — retry until valid input is given

## Steps

1. **Define `get_player_pos()`**
   This function encapsulates the input/validation logic so it can be called twice cleanly.

2. **Ask for input in `x,y,z` format**
   Use `input()` inside an infinite loop. The loop only exits by returning a valid tuple.

3. **Split and validate**
   - Split the raw string on `,` — if the result does not have exactly 3 parts, print "Invalid syntax" and retry.
   - For each part, strip whitespace and try to convert it to `float`.
   - If any conversion fails, print the error and retry from the prompt.

4. **Return a tuple**
   Once all three values are valid floats, pack them into a `tuple` and return it. Tuples are immutable — the coordinates cannot be accidentally changed later.

5. **Calculate distances**
   - To origin: `sqrt(x² + y² + z²)`
   - Between two points: `sqrt((x2-x1)² + (y2-y1)² + (z2-z1)²)`
   - Round to 4 decimal places with `round(value, 4)`.

## Key Insight
A **tuple** is the right choice here because coordinates are a fixed-size, immutable group. Trying to modify `pos1[0]` after the fact raises a `TypeError` — the data is locked.

## Expected Behaviour
```
=== Game Coordinate System ===

Get a first set of coordinates
Enter new coordinates as floats in format 'x,y,z': hello world
Invalid syntax
Enter new coordinates as floats in format 'x,y,z': 1.0 , 2.5, 3.0
Got a first tuple: (1.0, 2.5, 3.0)
It includes: X=1.0, Y=2.5, Z=3.0
Distance to center: 4.0311

Get a second set of coordinates
Enter new coordinates as floats in format 'x,y,z': 4,abc,5
Error on parameter 'abc': could not convert string to float: 'abc'
Enter new coordinates as floats in format 'x,y,z': 4,5,6
Distance between the 2 sets of coordinates: 4.9244
```
