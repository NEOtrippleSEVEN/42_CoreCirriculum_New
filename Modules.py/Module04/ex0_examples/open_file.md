

```Python
from pathlib		#1
import Path			

script_dir = Path(__file__).parent	#2
file_path = script_dir / "file_name.txt" #3

with open(file_path, 'r') as file: #4
	contents = file.read()
	print(contents)
```

1. `from path lib` Here you are reaching into the `pathlib` module and taking out just the `Path()` class.

2. `script_dir = Path(__file__).parent` Becuase `Path` is from the lib, python interprets `/` differently as of the typicall dicision symbol. This make the `/` a safe cross-platform path joiner.

3. `with open(file_path, 'r') as file:` This is called "Context Manager". the `with` keyword creates a temp safe zone. It opens the file, assigns it to variable `file`, and executes the indented code below it. ~~Magic~~ as soon as the indentation ends, it atomatically closes the file.


## The Core File Modes
When you use `open()`, the second argument dictates your permissions. 
Three Main argument dications:
> `r` = (READ) Look but don't touch. If != existence then py throws error

>`w` = (WRITE) Total overwritem. If file has text in it, write deletes everything and starts completly fresh.

>'a' = (APPEND) Add to bottom. This preserves all existing text simply tacks your new data onto the end. If the file doesn't exist, it creates it. 

Example Appending:
```python
with open(file_path, 'a') as file:
	file.write("\nThis is a new line added at the bottom!")
```

### To learn more check out the following:

1. File I/O: Learn the difference between `file.read()` and `file.readline()`.

2. Context Managers(`with` statments): Understand how python handles resources. It's not just for fules, it's used for connecting DBs and network streams too.

3. The `pathlib` Module: This is the modern way to handle file paths.

4. Dunder Variables: Look into what `__files__` and `__name__` do. they are secret variables Pythonsets up in the background everytime a script runs.
