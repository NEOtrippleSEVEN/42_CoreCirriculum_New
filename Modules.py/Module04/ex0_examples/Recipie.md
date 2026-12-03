# Python Module 4

>ex0/ft_ancient_text.py

Program Instructions:
1. Get the name of a file from the command line 

2. Read the file's contents

3. Displays contents as the "cat" command would.

4. Add Headers and Footers as shown in example. (refer to .pdf)

5. Handle the various failure cases (non-existing files, inaccessible file etc..)


Things to know (respectivley):

1. Getting the name of the file in the command line.

	a. To do this your script needs to "listen" to what you type in the 		terminal when you run it. 

	b. Learn: Command Line arguments 

	c. Specific Tools: the `sys` Module, specifically `sys.argv`. You will need to learn how `sys.argv` stores the words you type in the terminal as a list, and how to grab the second item in that list (which will be your file name)


2. Read the file's contents

	a. Learn: File I/O and Context Managers

	b. Specific Tools: The `with open(filename, 'r') as file:` Syntax/ You will also need to decide how to read it. Reading the whole thing at onec (`file.read()`) versus reading it line-by-line (`for line in file:`), which is often safer for large files. 


3. Display Contents as the "cat" command would

	a. Learn: Standard output manupulation

	b. Specific Tool: Standard `print()` function's hidden parameters. By default, `print()` adds a hidden "newline" (Enter Key) at the end of whatever it prints. If your test file already has newlines, using standard `print()` might result in double-spaced text. You will need to learn how to use `print(text, end="")` to prevent that 
	

4. Add Headers amd Footers

	a. Learn: String Formatting and logical program flow

	b. Tools: Standard `print()` statements placed strategically before your file-reading loop begins (for the header) and after the file finished reading (for the footer)

5. Handle the various failure cases

	if a user types a file name that doesn't exist, or a file they 			don't have permission to open, the program shouldn't crash. It 			should fail gracefully, telling the user what went wrong

	a. Learn: Expection Handling

	b. Tools: The `try..except` block. You will need to learn how to catch `FileNotFoundError` for non-exisitng files and `PermissionError` for inaccessible files. 