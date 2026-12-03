	Note: Both `Calling code` and ` Imports` are fundamentally the same concept yet with different implementations.

Key differences: 

1. __*Imports*__ traverse the `PYTHONPATH` or your project's directory structure to find Python Modules (.py files)

2. __*Calling Code (File Path)*__: Traverses the __*Operating System's file tree*__  to load data, writes files, or executes other scripts.


## Imports (Absolute / Relativ)

> This traces the exact location from the project root or the system root, meaning they work exactly the same way no matter where the command is executed from. 

1. __Python Import__: `from my_project.utils.helpers import my_function` (Traces from project root)

2. __Calling Code__: `with open("/User/name/project/data.txt", "r") as f:` traces from your computer's root. 


## Calling code 

> Calling code of a distant module from another distant module generally relies on either dynmaic importing, sys path mapping, or network/IPC calls. 
>> This depends on wether "distant" refers to a file path, a dependency, or a completley different physical machine. 

You can do this using the following methods:

>---
### Method 1: using `sys.path.append` (QUICKEST)

> By Dynamically inserting the directory of your target module into python search path. 

```py
import sys
import os

# Get abolsut path 
distant_module_dir = os.path.abspath(os.path.join(
	os.path.dirname(__file__), '../path/to/distant/folder'))

# Add it to the sys path
if distant_module_dir not in sys.path:
	sys.path.append(distant_module_dir)

# Import the module (without .py extension) and call function
import distant_module_dir
distant_module_name.function_name()
```
>---
### Method 2: The `importlib` method (Best for string-based Path)

> With this method you can import a file from a specific location without modifying global system paths

```py
import importlib.util
import os

# Define the full path .py file
file_path = os.path.abspath("/absolute/path/to/distant_module.py")

# Load the module specs
spec = importlib.util.spec_from_file_location(
	"distant_module_name", file_path)
module = importlib.util.module_from_spec(spec)

# Execute the module to make it usable
spec.loader.exec_module(module)

# Call your function specific function
module.function_name()
```


## When to use what?

- __*Python Imports*__: is generally recommended by `Python's PEP 8` to use absolute imports becuase they don't break if you move a file into a different folder.

- __*Calling Code:*__ Relative paths are highly perferred for portability. If you share a project, absolute paths (like `/C/Users/Name/...`) will break for everyone else. Relative paths (`../data/file.csv`) allow the code to run anywhere. 