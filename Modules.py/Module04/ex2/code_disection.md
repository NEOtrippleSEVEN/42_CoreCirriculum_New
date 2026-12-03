# Code Dissection (ft_stream_management.py)

## Part 1: Dissection 

```py
script_name = Path(sys.argv[0]).name
sys.stderr.write(f"usage: {script_name} <file>\n")
sys.stderr.flush()
sys.exit()
```
1. `Path(sys.argv[0]).name`: instead of printing the whole sys path, this line extracts only the finale filename.

2. `sys.stderr.write()` This bypasses `print()` & forces the string down the error channel. `write()` doesn't automaticall insert a `\n` this must be done manually. 

3. `sys.stderr.flush()`: Tells OS not to wait for mem buffer to fill, yet show stderr directly on screen.

## Part 2: Concept Deep Dive

1. `hasattr()` 

> *Definiton*: BUilt-in function that checks if an object has a specific property or method before you try to use it. Stand for "Has attribute" and returns `True` or `False`

> *Syntax*: `hasattr(object, "attribute_name")`

*Why we use it:*
Trying to call a method that doesn't exist will crahs your program with and `AttributeError.hasattr()` let's you peek ahead safely. 

*Real-world use case:*
Imagine building a media player plugin system. You wnat to check if a plugin has a 'shuffle()` attribute before triggering it:
```py
if hasattr(plugin, "shuffle"):
	plugin.shuffle()
else:
	print("This plugin doesn't support shuffling.")
```
>----
### 2. Three Sacred Streams (`stdn`, `stdout`, `stderr`)
> Every Program you run in a terminal is automatically hooked up to three opne I/O data pipelines. aka Text Plumbing 

*Stream:* `sys.stdin` , `sys.stdout`, `sys.stderr` 

*Name:* -- Standard Input -- Standard Output -- Standard Error

*Direction:* -- In Program -- Out of Programm -- Out of Program --

*Default Dest*: -- Keyboard -- Terminal Screen -- Terminal Screen --

*Primary Use Case*: -- Reading man. user input -- Normal output success message -- Error logs, crahs alerts etc.. --

#### When and how to use them 

> sys.stdout 🟢
- *When:* For any output that represents the successful, intended result of your program

- *How:* `print("Hello")` is jsut a shortcut for `sys.stdout.write("hello\n")`. Like this you have more control

> sys.stderr 🔴
- *When:*  For *all* exceptions, usage instructions, warnings, and error messages. 

- *why it matters:* If a user redirects your program's successful output to a file (`python3 script.py > output.txt`), `stdout` text goes into the file but `stderr` messages will still pop up on their screen. Critical errors never missed.

- *How:* 
```python
sys.stderr.write("Something went wrong!\n")
sys.stderr.flush()
```

> sys.stdin 🔵

- *When:* When need to caputre user keystrokes without using high-level `input()` wrapper, or when your script is designed to process data fed directly from another terminal command. 

- *How:* caputres everything typed until user hits "Enter"
```python
raw_input = sys.stdin.readline()
```
>----
### 4. Context Manager `with open(...)`
> The `with` keyword introduces a *Context Manager*, it acts like a temp, protected sandbox.

Methods secretly called When `with open(...)` is called in python 

1. `__enter__()`: Opens the file and safely binds it to your variable name (like `as file`).

2. `__exit__()`: No matter what happens inside the indented block, it always closes the file. Automatically shuts the file pipe and frees your computer's memory.
>---
### 5. Streaming Iterator `for line in file:`

> If you have a 10gb txt file and you run `file.read()` python will try to download the whole 10gb inot RAM, instantly freezing your OS.

> Using Streaming iteration `for line in file:` iterates smartley

1. Python loads a tiny fraction of the file (a buffer) into memory

2. It scans forward through the characters until it hits a newline marker (`\n`). 

3. It pauses, packages everything it found up to that point as a string, and hans it to your `line` variable inside the loop.

4. On the next loops iteration, it remembers exactly where it's cursor left off, scans for the next '\n', and repeats. 

> This is called *Lazy Evaluation* it means you can process a file containing Billions of lines using almost zero computer memory. 

>----
### 6. `rstrip()`, `lstrip()` and `strip()`

>`rstrip()` 
>>(right strip): starts at the absolute end (right side) of the string and walks backwards, deleting specified characters until it hits a character that isn't on its hit list. 

> `lstrip()`
>> (leftstrip): Starts at absolute beginning (left side) of the string and walks forwards elimianting pointed char.

> `strip()`
>> (Both sides): Runs both left and right sweeps simultaneously. 

By default if you don't pass any argument (e.g `line.strip()`), python hit list includes all whitespace chars: space `  `, tabs `\t`, and newline `\n`. 

However you can pass a custom string of char to act as a target list. Python treats your argument as a set of individual char to delete. 
```python
text = "###---ERROR_CODE_404---###\n"

# 1. chop the newline off the right
step1 = test.rstrip("\n") # Becomes: "###---ERROR_CODE_404---###"

# 2. Chop hastags and dahses off both ends
step2 = step1.strip("#-") # Becomes: "ERROR_CODE_404"
```
