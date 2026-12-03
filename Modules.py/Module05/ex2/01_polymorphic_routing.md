# Topic Breakdown: Polymorphic Routing & State Management

## The Core Concept
Polymorphism in object-oriented programming allows different classes to be treated as instances of the same class through a shared interface. In our Data Pipeline, this means the `DataStream` doesn't need to know *what* kind of processor it's talking to, only that it *is* a processor that obeys the `DataProcessor` rules.

## The Architecture
Instead of writing a massive, fragile `if/else` block (e.g., `if type == int... elif type == str...`), we reverse the responsibility. The router (`DataStream`) broadcasts the data, and the processors themselves decide if they can handle it. 

### Key Advantages
1. **Extensibility (Open/Closed Principle):** If we need to add a `VideoProcessor` tomorrow, we don't touch the `DataStream` code at all. We just build the new processor and register it. The system is open for extension but closed for modification.
2. **Encapsulation:** The `DataStream` is a "dumb" router. It holds no state about the data. The counters (`_total`, `_items`) live exclusively inside the specific processors.
3. **Decoupling:** If the `LogProcessor` breaks, the `NumericProcessor` keeps running perfectly. They are isolated.

## The Defense
If asked why `DataStream` shouldn't manage the counters itself:
"Because `DataStream`'s only job is routing. If it manages data state, it violates the Single Responsibility Principle. By keeping state inside the processors, they remain self-contained, testable units."

## Code Dissection: Polymorphic Routing

### The Registration Phase
```python
def register_processor(self, proc: DataProcessor) -> None:
    self._processors.append(proc)

```

### Routing Engine

```py
def process_stream(self, stream: list[Any]) -> None:
    for element in stream:
        matched = False
        for proc in self._processors:
            if proc.validate(element):
                proc.ingest(element)
                matched = True
                break
```

What's happening:

1. The Broadcast Loop: We iterate over the incoming raw stream.

2. The Polymorphic Call: proc.validate(element). DataStream doesn't know how validation works. It just blindly trusts that because proc is a DataProcessor, it has a .validate() method that returns a boolean.

3. The Handoff: proc.ingest(element). Again, the router doesn't care how the data is stored, just that the method exists.

4. The Short-Circuit: break. Once a processor claims the data, we stop asking the others and move to the next element in the stream.

### State Management 
```py
class NumericProcessor(DataProcessor):
    def ingest(self, data: Any) -> None:
        # ... validation logic ...
        self._items.append(str(data))
        self._total += 1
```
What's happening:
1. State is mutated locally. 

2. The processor updates its own internal buffer (_items) and its own historical record (_total). 

3. When the router sends batch 1 and batch 2, the NumericProcessor instance persists in memory, allowing _total to climb from 4 to 8, then to 11.