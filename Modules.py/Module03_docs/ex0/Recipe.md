# Recipe: Command Quest (ex0)

## What You Are Cooking
A script that inspects its own command-line arguments and reports them back to the user in a structured way.

## Ingredients
- `import sys` — gives access to `sys.argv`
- `len()` — counts elements in a list
- `print()` — output to the terminal
- f-strings — format values inline in strings

## Steps

1. **Import `sys`**
   You need the `sys` module to access `sys.argv`, the list Python automatically populates with the command-line arguments.

2. **Print the header and program name**
   `sys.argv[0]` is always the script's own filename. Print it regardless of what else was passed.

3. **Check how many arguments were received**
   If `len(sys.argv) == 1`, the only element is the script name itself — the user gave nothing extra. Print "No arguments provided!".

4. **If arguments exist, list them**
   Use `range(1, len(sys.argv))` to walk from index 1 onwards (skipping the script name at index 0). Print each one with its position number.

5. **Always print the total**
   `len(sys.argv)` includes the script name, so the total is always at least 1.

## Key Insight
`sys.argv` is just a plain Python **list of strings**. Every argument — even numbers like `42` — arrives as a string. Index 0 is always the program name; user arguments start at index 1.

## Expected Behaviour
```
$ python3 ft_command_quest.py
=== Command Quest ===
Program name: ft_command_quest.py
No arguments provided!
Total arguments: 1

$ python3 ft_command_quest.py hello world 42
=== Command Quest ===
Program name: ft_command_quest.py
Arguments received: 3
Argument 1: hello
Argument 2: world
Argument 3: 42
Total arguments: 4
```
