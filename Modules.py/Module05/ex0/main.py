import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from ex0.data_processor import (
    DataProcessor,
    NumericProcessor,
    LogProcessor,
    TextProcessor,
)

if __name__ == "__main__":
    print("=== Code Nexus - Data Processor ===\n")

    # Numeric Processor Testing
    print("Testing Numeric Processor...")
    num = NumericProcessor()
    print(f"Trying to validate input '42': {num.validate(42)}")
    print(f"Trying to validate input 'Hello': {num.validate('Hello')}")

    print("Test invalid ingestion of string 'foo' without prior validation:")
    try:
        num.ingest("foo")
    except ValueError as e:
        print(f"Got exception: {e}")

    print("Processing data: [1, 2, 3, 4, 5]")
    num.ingest([1, 2, 3, 4, 5])
    print("Extracting 3 values...")
    for x in range(3):
        rank, val = num.output()
        print(f"Numeric value {rank}: {val}")

    # Text Processing Testing
    print("\nTesting Text Processor...")
    txt = TextProcessor()
    print(f"Trying to validate input '42': {txt.validate(42)}")

    print("Processing data: ['Hello', 'Nexus', 'World']")
    txt.ingest(['Hello', 'Nexus', 'World'])

    print("Extracting 1 value...")
    rank, val = txt.output()
    print(f"Text value {rank}: {val}")

    # Log Processor Testing
    print("\nTesting Log Processor...")
    log = LogProcessor()
    print(f"Trying to validate input 'Hello': {log.validate('Hello')}")

    log_data = [
        {'log_level': 'NOTICE', 'log_message': 'Connection to server'},
        {'log_level': 'ERROR', 'log_message': 'Unauthorized access!!'}
    ]
    print(f"Processing data: {log_data}")
    log.ingest(log_data)

    print("Extracting 2 values...")
    for _ in range(2):
        rank, val = log.output()
        print(f"Log entry {rank}: {val}")
    print()
