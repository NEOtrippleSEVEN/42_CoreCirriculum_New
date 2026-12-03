import sys
from pathlib import Path

# 1. Run Ex0 Logic: Validate sys.argv, open the original file.

if len(sys.argv) != 2:
    target_file = Path(sys.argv[0]).name
    print(f"usage: {target_file} <file>")
    sys.exit()

target_file = sys.argv[1]

# 2. The Transformation Phase:
print("\n=== Cyber Archive Recovery & Preservation ===")
print(f"Accessing file '{target_file}'")
with open(target_file, 'r') as file:
    print("---\n")
    for line in file:
        print(line, end="")
    print("\n---")
    print(f"File '{Path(target_file).name}' closed\n\n")
print("Transformed Data:")
transfomed_lines = []
# 3. The Display Phase:
try:
    with open(target_file, 'r') as file:
        print("---\n")
        for line in file:
            cleaned_line = line.rstrip('\n') + "#\n"
            print(cleaned_line, end="")
            transfomed_lines.append(cleaned_line)
        print("\n---")
        print(f"File '{Path(target_file).name}' closed")
except FileNotFoundError:
    print(
        f"Error opening file {target_file}:"
        " [Errno 2] No such file or directory")
    sys.exit()

# 4. The Input Phase:
new_file_name = input("Enter new file name (or emtpy): ")
if new_file_name == "":
    sys.exit()
else:
    print(f"Saving data to '{new_file_name}'")
    try:
        with open(new_file_name, 'w') as file:
            file.writelines(transfomed_lines)
        print(f"Data saved in file '{new_file_name}'")
    except PermissionError:
        print(f"Error writing to file {new_file_name}: Permission denied.")
