# Module 06 - The Alchemist

- Using `__init__.py` transforming a simple folder into a package. 

- Calling the code of a distant module from a distant module. 

- Managing abolsute VS relative imports 

- Avoiding circular dependecies

> Using the information above you will learn how to build a complete Python package.
>> Focus on understanding *How imports work*!! 


## __init __.py 

> Using `__init__.py` you can create a package from a folder, but how?

How it works... 

- A directory wihtout an `__init__.py` file is a *namespace Package*, which behaves differently from a regular package and may cause slower imports.

- A *Package* is a directory containing one or more Python Modules. It's purpose is to organise large projects and code reusability.

- A `namespace package` isa special type of package that allows you to split a single package across multiple, seperate directories in your computer.

- You can use `__inti__.py` to explicitly define a package's *Public API* by importing specific modules or functions into the package namespace.

- The code inside `__init_.py` runs only once during the first import. 


```BASH
example (packages):

pip install mycorp-auth
pip install mycopr-database

import mycorp.auth
import mycorp.database
```


## What is __init __.py for? 

> `__init__.py` Declares a folder as a Regular Python Package 

1. The `__init __.py` is a source file, which is also a module. Rather than a regular package. 

2. The existence of `__init __.py` makes the python loader indentify it's containing directory as a regular package. 

> Meaning you can import the whole directory, specific modules in it, individual functions, variables and classes from the module suin ght package name. 

3. The `__ init__.py` may be an empty file, in which case it serves only to identify a package. 

## None emtpy __init __.py

> If the `__ intit__.py` does contain code, then the code will be executed when the package is first imported. 

Teh code in `__init __.py` can perform a variety of usefule tasks: 

1. Import other modules or packages 

2. Define it's own functions or data. 

3. When a package is imported all of it's code, along with everything else becomes accessible to the importing module.

> Example setup:
```markdown
tools_project/
|
|__ tools/
	|__  __init__.py
```
Porject (Tools_project) --> Package(tools) --> coded pacakge (__init __.py) 

code inside (__ init__.py):
```py
__version__ = "1.0.0"
magic_number = 42
```

When you import anduse the packages the following happens:

```py idle 
>> import tools 
>> tools.__version__
'1.0.0'
>> tools.magic_number
42
```