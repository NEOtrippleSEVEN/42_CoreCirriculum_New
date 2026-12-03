import sys
from pathlib import Path
# Validate arg
if len(sys.argv) != 2:
    script_name = Path(sys.argv[0]).name
    print(f"usage: {script_name} <file>")
    sys.stderr.flush()
    sys.argv.close() if hasattr(sys.argv, 'close') else sys.exit()
target_file = sys.argv[1]
transformed_lines = []
print("=== Cyber Archives Recovery & Perservation ===")
# Check file existence
try:
    with open(target_file, 'r') as file:
        print(f"Accessing file '{target_file}'")
        print("---\n")
        # Read and print original file passed to terminal
        original_lines = file.readlines()
        for line in original_lines:
            print(line, end="")
        print("\n---")
        print(f"File '{Path(target_file).name}' closed.")
        print("\nTransformed Data")
        print("---\n")
        for line in original_lines:
            cleaned_line = line.rstrip('\n') + "#\n"
            print(cleaned_line, end="")
            transformed_lines.append(cleaned_line)
        print("\n---")
except FileNotFoundError:
    sys.stderr.write(
        f"[STDERR] Error opening file '{sys.argv[1]}':"
        f" [Errno 2] No such file or directory: '{sys.argv[1]}'\n")
    sys.stderr.flush()
    sys.exit()
# Input Stream Reading
sys.stdout.write("Enter new file name (or emtpy): ")
sys.stdout.flush()
# Read the Keystrokes
user_response = sys.stdin.readline()
new_file_name = user_response.rstrip('\n')
if new_file_name == "":
    sys.exit()
print(f"Saving data to '{new_file_name}'")
try:
    with open(new_file_name, 'w') as file:
        file.writelines(transformed_lines)
    print(f"Data saved in file '{new_file_name}'")
except PermissionError:
    sys.stderr.write(
        f"[STDERR] Error opening file '{new_file_name}': Permission denied\n")
    sys.stderr.flush()
