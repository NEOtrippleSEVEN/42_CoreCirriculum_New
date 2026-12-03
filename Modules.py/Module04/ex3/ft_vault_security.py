
def secure_archive(filename, action="read", content=""):
    try:
        if action == "read":
            with open(filename, 'r') as file:
                data = file.read()
                return (True, data)
        if action == "write":
            with open(filename, 'w') as file:
                data = file.write()
                return (True, f"Contents successfully written to {filename}")
    except Exception as e:
        error_message = str(e)
        return (False, error_message)


print("=== Cyber Archives Security ===")

print("\nUsing 'secure_archive' to read from a nonexistent file:")
result1 = secure_archive("/not/existing/file")
print(result1)

print("\nUsing 'secure_archive' to read from an inaccessible file:")
result2 = secure_archive("/etc/passwd")
print(result2)
