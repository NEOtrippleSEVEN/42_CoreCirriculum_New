# Circular Imports in Python 

>What exactly a Circular Dependency is?

--- Definittion ---

Circular Imports occur when two or more modules mutually depend on each other at the same time forming a loop between them. 

These modules' dependency on each other result in the program getting stuck and generating circular import errors. 

--
### Example of a Circular Dependency.
```py
from b import B
class A:
	def __init__(self):
		self.b - B()

"from b import B" == Circular Dependency 
```


> What Exactly is a Circular Error?

-- Defintion --

Such Errors occur when both modules need something from each other, thus being busy with it's own taks of giving a taks and vise versa. 

Due to this an error would occur. 

--
```py
MOD1.py
# Import Module2
import mod2

def display1():
	print("I am Display1 from module1")

# using mod2's function display2
mod2.display2()

_____________________________________________
MOD2.py
import mod1

def display2():
	priont("I am display2 of module 2")

# Calling MOD1's function displqay1
mod1.display1()

```

## Circular Dependency in Real Wold Application 

```bash
	porject/
		main.py
		services/order_services.py
		repositories/order_repository.py
		models/order_model.py
```

```py

from services.order_service import OrderService

class Order:
	def __init__(self, id):
		self.id = id
		self.service = OrderService() --> # Circular Dependency

--- OR --- 

from models.order_model import Order

class OrderRepository:
	def get_order(self, id):
		return Order(id) --> # Circular Dependency

--- OR ---

from services.order_service import OrderService

if __name__ == "__main__":
	service = OrderService()
	order = service.repo.get_order(1)
	print(f"Fetched order: {order.id}")
```
