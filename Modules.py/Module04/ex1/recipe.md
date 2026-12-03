# Archive Creation 

Directory: ex1
Files: ft_archive_creation.py
Auth: `import sys`, `sys.argv`, `len()`, `open()`, `import typing`, `typing.IO`, `io.read()`, `io.write()`, `io.close()`, `print()`, `input()`

Objective: Create new archive entries (Perservation protocol)

1. Use the code from ex0
2. Imporve the Code to 

	a. Add special Archive char (#) at the end of each line. (to be 2087-compatible)

	b. Display New Content

	c. Ask user for the name of the file to save to, or leave it empty to avoid saving anything.

	d. If a file name is provided save the new content and display ending message.

> Create the file or replace it if alrdy exists

Output from previous ex:
```BASH
$> python3 ft_archive_creation.py ancient_fragment.txt
=== Cyber Archives Recovery & Preservation ===
Accessing file 'ancient_fragment.txt'
---
[FRAGMENT 001] Digital preservation protocols established 2087
[FRAGMENT 002] Knowledge must survive the entropy wars
[FRAGMENT 003] Every byte saved is a victory against oblivion
---
File 'ancient_fragment.txt' closed.
...
```

added Output:
```Bash
...Continuation...

Transform data:
---
[FRAGMENT 001] Digital preservation protocols established 2087#
[FRAGMENT 002] Knowledge must survive the entropy wars#
[FRAGMENT 003] Every byte saved is a victory against oblivion#
---
Enter new file name (or empty): new_fragment.txt
Saving data to 'new_fragment.txt'
Data saved in file 'new_fragment.txt'.


$> cat new_fragment.txt
[FRAGMENT 001] Digital preservation protocols established 2087#
[FRAGMENT 002] Knowledge must survive the entropy wars#
[FRAGMENT 003] Every byte saved is a victory against oblivion#
```


What is happening?
>-----   
1. Run Ex0 Logic: Validate sys.argv, open the original file.

2. The Transformation Phase:
    - Create an empty list called 'transformed_lines'
    - Loop through the original file line by line
    - Clean the line, add the "#", and append it to 'transformed_lines'

3. The Display Phase:
    - Print "Transform data:"
    - Print the dashes and loop through 'transformed_lines' to display them

4. The Input Phase:
    - Ask user for new file name using input()
    - IF the input is completely empty (""):
        - Do nothing and exit gracefully
    - ELSE:
        - Try to open(new_filename, 'w')
        - Write all the 'transformed_lines' into it
        - Print the success messages
        - Catch any writing/permission errors if they happen
>-----

1. Validate sys.argv
```py
if len(sys.argv) != 2:
	target = Path(sys.argv[0]).name
	print(f"usage: {target} <file>")
	sys.exit()

1.1 Open orginial file 
```py
file = sys.argv[1]
target_file = Path(sys.argv[0]).name
file.open(target_file)
```

2. Create Empty list:
```py
transfomed_lines = []
```
2.1 loop through the original file line by line
```py
try: 
	with open(target_file, 'r') as file:
		print("----")
		for line in file:
			cleaned_line = line.rstrip('\n') + "#\n"
			print(cleaned_line, end="")
			# 2.2 save it to your list 
			transfomred_lines.append(cleaned_lines)
except FileNotFoundError:
	print("Error")
```
2.2 Print dashes and loop through 'Transformed_lines' ^^^


3.Print Dsiplay:

```will do it in program```

4.Ask user for new file name using `input`
```py
new_file = input("New file (or create): ")

if new_file == "":
	print("Error Message")
	sys.exit()
else:
	open("new_file", 'w')
	file.write(transformed_lines)
	print("success")
```





```py
The Correction: 
Remember, sys.argv only holds what the user typed into the terminal to start the program (like ['ft_archive_creation.py', 'ancient_fragment.txt']). It doesn't know anything about the text inside the file.

The Logic: 
You will use the loop we just learned (for line in file:). As Python reads each line, you need to manipulate that string in memory. Because lines in a file end with a hidden \n, you can't just add # to the end, or it will look like this: 

line\n#. You need to trim the \n off, add the #, and add a new \n back!
```