from pathlib import Path
import sys
sys.argv

print("\n====================== Special Archives ======================")

file_path = Path(__file__).parent / "test_file.txt"

with open(file_path, 'r') as file:
    content = file.read()
    print(content)
    file.close()

# Use this to create a new file or completley overwrite file

with open(file_path, 'w') as file:
    file.write("Goodbye old data!\n This is the new Text!\n\n")
    file.close()
print("File completely overwritten successfully.\n")


# Appending is the safer option to writing

with open(file_path, 'a') as file:
    file.write("This line must be appended at the end fo the file.\n")
    file.close()
print("Successfully appended data!")

print("\n====================== FINITO  ================================")
