from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from alchemy.elements import (
	create_air
)

print("=== Alembic 3 ===")
print("Accessing alchemy/elements.py using 'from ... import ...' structure")
print(f"Testing create_air: {create_air()}\n")