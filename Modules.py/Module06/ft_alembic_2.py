from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
import alchemy.elements

print("=== Alembic 2 ===")
print("Accessing alchemy/elements.py using 'import ...' structure")
print(f"Testing create_earth: {alchemy.elements.create_earth()}\n")