# Code Dissection: Command Quest (ex0)

## Full Code
```python
import sys

print("=== Command Quest ===")
print(f"Program name: {sys.argv[0]}")

if len(sys.argv) == 1:
    print("No arguments provided!")
else:
    print(f"Arguments received: {len(sys.argv) - 1}")
    for i in range(1, len(sys.argv)):
        print(f"Argument {i}: {sys.argv[i]}")

print(f"Total arguments: {len(sys.argv)}")
```

## Line-by-Line Breakdown

### `import sys`
Loads the `sys` standard-library module. Without this, `sys.argv` is undefined.

### `sys.argv`
A **list of strings** automatically created by Python when the script starts.
- `sys.argv[0]` → the script's filename (e.g. `ft_command_quest.py`)
- `sys.argv[1]` onward → arguments the user typed after the script name
- Even if the user types `42`, it arrives here as the string `"42"`, not the integer 42.

### `if len(sys.argv) == 1`
`len(sys.argv)` counts how many elements are in the list. Because `argv[0]` is always present, a length of 1 means no user arguments were given.

### `range(1, len(sys.argv))`
Produces the indices `1, 2, 3, …, len-1`, which skips index 0 (the script name). This is one common way to avoid re-printing the program name with the argument list.

An alternative approach uses slicing: `for i, arg in enumerate(sys.argv[1:], 1)`.

### `f"Argument {i}: {sys.argv[i]}"`
An f-string evaluates expressions inside `{}` at runtime and inserts their string representation. Here `i` gives the position number and `sys.argv[i]` gives the value.

### `len(sys.argv)` for total
"Total arguments" counts everything including the program name, so it is always `(user args) + 1`.

## Things to Be Ready to Explain
- Why does `sys.argv[0]` exist even when the user provides no arguments?
- What is another way to avoid printing the program name when looping over the args?
- What type are the elements of `sys.argv`?
