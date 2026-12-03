# Stream Managment -- 

Update code from ex1 to do the following:

1. Validate arg count
```py
if len(sys.argv) != 2:
	target_file = Path(sys.argv[0]).name
	print(f"usage: {target_file} <file>")
	sys.exit()	
```
2. try: except: File existence 
```py
try:
	with open(sys.argv[1], 'r') as file:
		print(f"Accessing file {sys.argv[1]}")
except FileNotFoundError: 
	sys.stderr.write(f"[STDERR] Error opening file '{sys.argv[1]}': [Errno 2] No such file or directory: '{sys.argv[1]}'\n")
	sys.stderr.flush()
```
3. Reading directly from the input stream (instead of `input`)
```py
# 1. Manually print the prompt to stdout (remember flush = Immediatly)
sys.stdout.write("Enter new file name (or empty): ")
sys.stdout.flush()

# 2. Read the keystrokes until the user hits enter
user_response = sys.stdin.readline()
```
> The `sys.stdin` object acts like an open file stream pointing to your keyboard. You can read a single line form using `.readline()`

!!! 
When user types in file name and presses Enter, `.readline()` caputers the text plus `\n` itslef. 
This can corrupt New file name with trailing `\n` at the end equaling OS crashing !!!

fix = strip the trailing `\n` using `.rstrip`
```py 
new_file_name = user_response.rstrip('\n')
```

4. Edge Case Handling (waht ifs...)
```py 
# 1. sys.stdin.readline() Only capturing "Enter Key". user_response = '\n' only 

# 2. .rstrip('\n') makes new_file_name == "".

# 3. 