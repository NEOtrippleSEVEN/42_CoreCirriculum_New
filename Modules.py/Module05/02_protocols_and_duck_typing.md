### File 3: `02_protocols_and_duck_typing.md`
```markdown
# Topic Breakdown: Protocols & Duck Typing

## The Core Concept
Duck Typing is a core Python philosophy: *"If it walks like a duck and quacks like a duck, it must be a duck."* In statically typed languages (like C or Java), an object must explicitly declare inheritance from an interface to be used as that type. In Python, if an object simply *has* the required methods, it is accepted. 

`typing.Protocol` is the modern Python way to formalize Duck Typing. It allows us to define an interface contract without forcing classes to inherit from an Abstract Base Class (ABC).

## Protocol vs. ABC
* **ABC (Exercise 1):** Forced inheritance. `class NumericProcessor(DataProcessor)`. If you don't inherit, the type checker throws an error. Good for strict internal hierarchies.
* **Protocol (Exercise 2):** Structural subtyping. `CSVExport` doesn't inherit from anything. It just implements `process_output()`. Because the structure matches the Protocol, the type checker allows it. Good for plugin systems where external developers might write extensions without importing your base classes.

## The Architecture
By using a Protocol for the `ExportPlugin`, we built a true plugin system. The pipeline doesn't care if the exporter writes to CSV, JSON, a database, or a cloud bucket. As long as it can accept `list[tuple[int, str]]` in a `process_output` method, the pipeline accepts it.
```


### Code Dissection: `Protocols & Duck Typing`

## Defining the Contract
```py 
from typing import Protocol

class ExportPlugin(Protocol):
	def process_output(self, data: list[tuple[int, str]])-> None:\
		...
```

What's Happening? 

1. This is the blueprint `...` (ellipsis) is literally the Python syntax for an empty method body in a Protocol.

2. We are telling the static type checker (like `mypy`): "Any object passed to our system MUST have a method named `process_output` that takes a list of int/str tuples"

## Fulfilling the Contract (The Plugin)

```py 

class CSVEport:
	def process_output(self, data: list[tuple[int, str]]) -> None:
		if not data:
			return 
		print("CVS Output:")
		values = [str(item[1]) for item in data]
		print(",".join(values))
```

What's happening?

1. Notice the complete lack of `(ExportPlugin)` in the class definition. `CSVEport` is completly standalone. 

2. It fullfills the Protocol purely by coincidence of it's method signature. 

3. This is `Duck typing` in action 

### Executing The Contract 

```py 

def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
	for proc in self._processors:
		consumed_data = []
		items_left = len(getattr(proc, "_items", []))
		to_consume = min(nb, items_left)

		for _ in range(to_consume):
			consumed_data.append(proc.output())
		if consumed_data:
			plugin.process_output(consumed_data)
```

What's Happening? 

1. Type Injection: `plugin: ExportPlugin` enforces that whatever is passed in, obeys the Protocol

2. Safe Consumption: `min(nb, items_left)` prevents `IndexError` by checking how much data actually exists before popping it.

3. Execution: `plugin.process_output(consumed_data)`. The stream hands the safely formatted data off to the plugin, completly agnostic to whether that plugin is writing a `CSV` or `JSON`.
