import sys
from pathlib import Path

script_dir = Path(__file__).resolve().parent.parent
if str(script_dir) not in sys.path:
	sys.path.insert(0, str(script_dir))
import alchemy

print("=== Distillation 1 ===")
print("Using: 'import alchemy' structure to access potions")
print(f"Testing strength_potion: {alchemy.strength_potion()}")
print(f"Testing heal alias: {alchemy.heal()}")

