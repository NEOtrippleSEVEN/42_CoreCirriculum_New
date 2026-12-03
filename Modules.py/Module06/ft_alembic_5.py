from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from alchemy import create_air

print("=== Alembic 5 ===")
print("Accessing the alchemy module using 'from alchemy import ...'")
print(f"Testing create_air: {create_air()}\n")