# Data Processor 

Learning:

1. Use of `Abstract Classes` that inherit from `ABC` and define sthe common processing interface.

2. Three specialized classes that inherit from `DataProcessor` class, processing different kinds of data:
	a. `NumericProcessor`
	b. `TextProcessor`
	c. `LogProcessor`

3. Two abstract methods in `DataProcessor: output` -> checks validity of data for current data processor 
	a. Each specilaised class would need to override these methods.

4. One standard Method in `DataProcessor: output` which will output ingested data.


Constraints:

1. The `Validate` method will be defined as `validate(self, data: Any)->bool` in the `DataProcessor` class. (overriding methods in spec classes will share same sig.) The spec classes don't know waht data will be sent and must accept any data. Bool validates if data == True (can be ingested) data == False(cannot be ingested)

2. `Ingest` method: `ingest(self, data: Any) -> None` in the `DataProcessor` class. Overriding method has own signature to match expected types. Exception must be raised for none validated data before calling `ingest`. 

3. `Output` method: `output(self) -> tuple[int, str]` in the `DataProcessor` class. No need for override in spec classes. 

4. `NumericProcessor` ingests `int, float` and lists og both types (including mixed type lists). Converts data to string -> stores it internally -> waiting to be extracted using `output` method. Overriding `ingest` signature must refelct  the accepted types.

5. `TextProcessor` ingests `str` and lists of strings. Stores data interally --> waits to be extracted with `output` method --> `ingest` method sig. must reflect accepted types. 

6. `LogProcessor` ingests a `dict` of string key-value pairs, lists of that type. then it Converts data into st --> Stores internally --> extracted by `output` method. Overriding `ingest` method sig. must reflect accepted types.

7. `output` method: Extract oldest piece of data stored internally in `data processor`, along with associated processing rank within `data processor`. Then data is removed from data processor. 

Testing Architecture:

1. Create Instances for each specializes class. 

2. Test valid and invalid data for each class through `Validate` method. 

3. Test at least one invalid data item with `ingest` method wihtout prior validation. Check exception raising, mypy warning == purpose./

4. 
 
