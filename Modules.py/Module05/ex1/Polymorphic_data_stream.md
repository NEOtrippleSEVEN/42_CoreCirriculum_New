# Polymorphism & Datastream

> How does polymorphism allow the DataStream to handle different types of data types in the stream without knowing their specific implementetions?

### Polymorphism:

1. Allows `DataStream` to rely strictly on an abstract interace def. (e.g `DataProcessor`). 

2. `DataStream Doesn't know nor care wether a processor treats input data as int, str, or API log.

3. It simply executes the unified contract operations `.validate()` and `.ingest()`.

### Benefits? 

1. Open/Closed Principle (OCP): 

	a. The system is *open* for extensions but *closed* for modifications. If you need to add a `DatabasePRocessor`, you don't touch the code inside `DataStream` yet you create a new subclass and register it. 

2. Decoupled Architecture: 

	a. Seperations of concerns is highly clean. `DataStream` handles stream transport management and tracking logistics, while the data validations rules and formate sepcs are safley encapsulated away inside individual processing elements. 