```python
class Dog():
	"A simple attempt to model a dog"
	
	def __init__(self, name, age):
		"Initialize name and attributes"
		self.name = name
		self.age = age
	def sit(self):
		print(self.name.title() + "is now sitting")
	def roll_over(self):
		print(self.name.title() + "Rolled over!")



my_dog = Dog('Charlie', 13)
print("My Dog's name is " + my_dog.name + ".")
print(f"My dog is {my_dog.age} years old.")


# ======= 	Accessing Attributes 	======= 

```

# Names Space 
>> Mapping from names to objects. Most implemented as python dictionaries. 
```Python
 abs()
``` 
Built in namespaces containing the built-in names is created when the python interpreter starts. But never deleted. 
Global names is created when the module definiton is read in. (Normally they exist until interpreter quits.)


# Scope 
>> A scope is a textual region of a python program where namespace is directly accessible. In terms of unqualitfied name attempts to find the name in the namespace. 

Although scopes are determined statically, they can be used dynamically. 
To rebind statements outside of the given inner scope, the 'nonlocal' statements can be used. if not declared nonlocal, variables are read-only.

(Local variables are already determined statically)

the 'global' statement can be used to indicate that particular variables live in the global scope and should be re-bound. the 'nonlocal' statement indicates that particular variables live in an enclosing scope and should be there. 

## Scope and namespaces Example  
```Python
def scope_test():
	def do_local():
		spam = "Local spam"

	def do_nonlocal():
		nonlocal spam
		spam = "nonlocal spam"
	def do_global():
		global spam
		spam = "global spam"
	
	spam = "test spam"
	do_local()
	print("After local assignment:", spam)
	do_nonlocal()
	print("After nonlocal assignment:", spam)
	do_global()
	print("After global assignment",spam)

scope_test()
print("In global scope:", spam)
```
