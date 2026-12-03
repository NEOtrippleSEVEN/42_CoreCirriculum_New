# Core Architecture Definitions & Concepts

This document defines the underlying software engineering principles used in the Data Pipeline architecture. 

## 1. Polymorphism
**Definition:** The ability to treat objects of different classes as if they were objects of the same class, provided they share the same interface.
* **The "Plain English" Translation:** Calling the exact same method on different objects and trusting each object to do its own specific version of the job.
* **Simple Example:** You have a list with a `Dog` object and a `Cat` object. You loop through the list and call `.speak()` on both. The Dog barks, the Cat meows. You didn't need to write `if type == Dog`.
* **In our code:** `DataStream` calls `proc.ingest(element)` on whatever processor is handed to it, whether it's Numeric, Text, or Log.

## 2. Duck Typing
**Definition:** A programming concept (common in Python) where the type or class of an object is less important than the methods it defines. 
* **The "Plain English" Translation:** "If it walks like a duck and quacks like a duck, treat it like a duck." We don't care about the object's pedigree, only its behavior.
* **Simple Example:** A function expects a file object so it can call `.read()`. You pass it a custom `FakeStringFile` object that also happens to have a `.read()` method. Python accepts it perfectly.
* **In our code:** The CSV and JSON export plugins are Duck Typed. They don't inherit from any base export class, they just happen to have the required `process_output()` method.

## 3. Protocol (Structural Subtyping)
**Definition:** A formalized way to document and enforce Duck Typing using Python's `typing` module. It defines a structural contract.
* **The "Plain English" Translation:** A VIP bouncer list of requirements. "I don't care who your parents are (no inheritance), but to get in here, you must have a method named exactly `process_output`."
* **Simple Example:** Defining an `Iterable` protocol that just says "anything passed here must have an `__iter__` method."
* **In our code:** `ExportPlugin` is a Protocol. It forces the `DataStream`'s type checker to ensure whatever plugin gets passed in actually has the `process_output` method, preventing runtime crashes.

## 4. Abstract Base Class (ABC)
**Definition:** A class that cannot be instantiated on its own and is used solely to define a strict template for subclasses (Nominal Subtyping).
* **The "Plain English" Translation:** A strict parent contract. If you inherit from me, you are forced by law to build these specific methods, or the program will crash on startup.
* **Simple Example:** A `Vehicle` ABC with an abstract method `start_engine()`. You can't just build a `Vehicle`. You must build a `Car(Vehicle)`, and you *must* write the `start_engine()` code.
* **In our code:** `DataProcessor` is the ABC. We forced every specific processor to actually build `.validate()` and `.ingest()`.

## 5. Encapsulation
**Definition:** The bundling of data (attributes) and the methods that operate on that data into a single unit (a class), while restricting direct access to some of the object's components.
* **The "Plain English" Translation:** Keep your internal mess to yourself. Other classes shouldn't be poking around inside your variables. 
* **Simple Example:** A `BankAccount` class has a `_balance` variable. Outside code shouldn't do `account._balance = 1000000`. It should have to use `account.deposit(1000000)`.
* **In our code:** The `_items` array and `_total` integer are tucked inside the specific processors. `DataStream` doesn't know they exist; it just calls `.output()` to get what it needs.

## 6. Single Responsibility Principle (SRP)
**Definition:** A class or module should have one, and only one, reason to change. It should do exactly one job.
* **The "Plain English" Translation:** Don't build a Swiss Army Knife class that handles routing, database connections, UI rendering, and math all at once.
* **Simple Example:** A `Chef` class cooks. A `Waiter` class delivers food. If the menu changes, you update the Chef. If the table layout changes, you update the Waiter. 
* **In our code:** `DataStream` is solely responsible for *routing*. `NumericProcessor` is solely responsible for *validating and storing numbers*.