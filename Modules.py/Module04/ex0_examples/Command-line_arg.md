# Command line Arguments

definition:

> Command line arguments are values passed to a script when running it from the terminal.
They act like inputs allowing you to change a program's behaviour without modifying code. ;)

``` 
> Example < 

python add.py 10 20
```
- `python`: runs interpreter 
- `add.py`: script name
- `10 20`: arguments passed to the program


## Ways to Handle Command Line Arguments
using the following built-in models, python allows us to handle command-line arguments


1. *sys module*: Gives acces to argunts as a list (sys.argv)

2. *getopt module*: helps parse arguments similar to how options work in Unix/Linux commands.

3. *argparse moduel*: Most powerfule & user-friendly way to define, parse, and handle arguments.

## 1. Using sys.argv
Simplest way to acces command line arguments in python.
It provides sys.argv that saves everythihgn typed in after `python` in the command line.

- *sys.agrv* : A list in Python that contains all the command arguments.

- *sys.argv[0]* : Always holds the name of the script being executed (e.g `add.py`)

- *sys.argv[1:]* : Holds the actual argument you pass (e.g `10 20`)

```Python
import sys

print("Total Arguments:", len(sys.argv))
print("Script name:", sys.argv[0])
print("Arguments:", sys.argv[1])

total = 0
for arg in sys.argv[1]:
	total += int(arg)
print("Sum =", total)
```
```Bash
Run:

python add.py 5 10 15


output:

Total arguments: 4
Script Name: add.py
Arguments: ['5','10','15']
Sum = 30
