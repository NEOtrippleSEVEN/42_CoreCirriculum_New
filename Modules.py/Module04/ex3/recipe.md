# Vault Security

Directory: 			ex3/
Files to Submit: 	ft_vault_security.py
Authorized:			open(), read(), write(), print()

## 1. Define the function

Parameters:
- *filename* 
- *action* (optional, default="read")
- *content* (optional, default="")
```py
def secure_archive(filename, action="read", content=""):
```
1.1 Function returns a Tuple (True/False)
```py
return(True, "File contents fo here")
return(False, "[Errno 2] No such file..")
```
## Inside the function 
```py
try: 
	check if action == "read":
		with open(filename, 'r') as file:
			data = file.read()
			return(True, data)
	check if action == "write":
		with open(filename, 'w') as file:
			data = file.write()
			return(True, f"Contents successfully written to 				{file}")
except Exception as e:
	catch errors (FileNotFoundError, PermissionError)
	convert the error to a string using str(e)
	return(False, stre(e))
```
## 3. Test Phase (outside function)

1. Print main header: `=== Cyber Archives Security ===`

2. Test 1: Call `secure_archive` with an inaccessible file == Print Tuple outcome

3. Test 2: Call `secure_archive` with inaccessible file and print outcome. 
 
4. Test 3: Call `secure_archive` to read the real file.

5. Test 4: Call `secure_archive` to write to a file.

