# Typing -- Support for Type hints 

What are type -- Type Hints -- ?

> Type hints or annotations are special syntax that allows declaring the expected type of a variable & function argument. 
e.g  

```py
# Variable & function type hints 
age: int = 25;
def greet(name:str) -> str:
	return f"Hello, {name}!"

# Function Return Type
def add_numbers(x: int, y: int) -> int:
	return x + y

# Optional Types & Collections 
from typing import Optional, List, Tuple

def get_user(id: int) -> Optional[str]: 
	#Get_user function can return either str or int
	return None if id == 0 else "User"

def sum(num: List[int]) -> int:
	return sum(num)
	# the sum_numbers function expects a list of ints

def get_name_and_age() -> Tuple[str, int]:
	return("ABC", 25)
	# Function returns a tuple witha a str and an int
```
> Tuple  == A collection of ordered and immutable elements. Once created cannot be changed or modified. 


Type Hint Cheat Sheet:
```txt
https://mypy.readthedocs.io/en/stable/cheat_sheet_py3.html
```



## Specific Types (Aliases, NewType, Callable Objects, etc..)

### Type Aliases 
> A type alias is deined using the `type` statement, which creates an instance of `TypeAliasType`. 

In the folloiwng example, `Vector` and `list[float]` will be treated equally by static type checkers

```py
type Vector = list[float]

def scale(scalar: float, vector: Vector) ->Vector:
	return [scalar * num for num in vector]

# passes type checking; a list of floats qualifies as a vactor. 
new_vector = sclae(2.0, [1.0, -4.2, 5.4])
```
Type Aliasses are useful for simplifying complex type sigantiures: 
```py
from collections.abc import Sequence

type ConnectionOptions = dict[str, str]
type Address = tuple[str, int]
type Server = tuple[Address, ConnectionOptions]

def broadcast_message(message: str, servers: Sequence[Server]) ->None:
	# Code implementations here 

# The static type checker will treat the previous type sig as being exactly equivalent to this one--> 

def broadcast_message(
	message: str
	servers: Sequence[tuple[str, int], dict[str, str]]
)-> None:
	...
```
>---
### NewType
> Use `NewType` Helper to create distinct types:
```py
from typing import NewType

userId = NewType('UserId', int)
some_Id = UserId(524313)
# NEW type created
```
- Note that the type checker will treat the new type `UserId` as a subclass of the original type.

It is also invalid to create a subtype of `Derived` value:
```py
from typing import NewType

UserId = NewType('UserId', int)

# Fails at runtime and does not pass type checking 
class AdminUserId(UserId): pass
```
However it IS possible to create a `NewType` based on a 'Derived' `NewType`.
```py
from typing import NewType

UserId = NewType('UserId', int)

ProUserId = NewType('ProUserId', UserId)
```
>---
### Annotating Callabel Objects

> Functions or other `callable` objects - can be annotated using `collections.abc.Callable` or deprecated `typing.Callable`

- `Callable[[int], str]` signifies a fucntion that takes a single parameter of type `int` and return `str`.

for Example:
```py
from collections.abc import Callable, Awaitable

def feeder(
	get_next_item: Callable[[], str]
	) ->None:
	# Body

def async_query(on_success: Callable[[int], None],
	on_error: Callable[[int, Exepction], None]
	)->None:
	# Body

async def on_update(value: str)->None:
	# Body

callback: Callable[[str], Awaitable[None]] = on_update
```
