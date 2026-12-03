from pathlib import Path
import sys
import typing
sys.argv
typing.IO

file_path = sys.argv[0]
target = Path(sys.argv[0]).name

# Handle Edge Case 1: 2. index not found

if len(sys.argv) != 2:
    print(f"usage: {target} <file>")
    print()
    sys.exit()

# Invalid file
# 1. Print header
print("=== Cyber Archives Recovery ===")
# Check 2. argument

try:
    with open(sys.argv[1], 'r') as file:
        print("---")
        for line in file:
            print(line, end="")
        print("---")
    print(f"File '{sys.argv[1]}' closed.")
except FileNotFoundError:
    print(f"\nAccessing file '{sys.argv[1]}'")
    result = f"Error opening file '{sys.argv[1]}':"
    result += f"[Errno 2] No such file or directory: '{sys.argv[1]}'"
    print(result)

except PermissionError:
    print(f"\nAccessing file '{sys.argv[1]}'")
    result = f"Error opening file {sys.argv[1]}: "
    result += f"[Errno 13] Permission denied: '{sys.argv[1]}'"
    print(result)

except Exception as e:
    print(f"An unexpected error has occured: {e}")
