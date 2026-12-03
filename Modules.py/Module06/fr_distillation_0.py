import sys
from pathlib import Path
script_dir = str(Path(__file__).resolve().parent.parent)
if script_dir not in sys.path:
	sys.path.insert(0, str(script_dir))

from alchemy.potions import healing_potion, strength_potion

results = "=== Distillation 0 ===\n"
results += "Direct access to alchemy/potions.py\n"
results += f"Testing strength_potion: {strength_potion()}\n"
results += f"Testing Healing_potion: {healing_potion()}\n"
print(results)


