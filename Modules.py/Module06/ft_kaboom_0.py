import sys
from pathlib import Path

script_dir = Path(__file__).resolve().parent.parent
if str(script_dir) is not sys.path:
	sys.path.insert(0, str(script_dir))

import alchemy 

print("=== Kaboom 0 ===")
print("Using grimoire module directly")
output = alchemy.grimoire.light_spell_record("Fantasy", "Earth, wind and fire")
print(f"Testing record light spell: {output}\n")
