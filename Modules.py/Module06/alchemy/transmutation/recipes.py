import sys
from pathlib import Path

root_dir = sys.path.append(str(Path(__file__).resolve().parent.parent))
if str(root_dir) is not sys.path:
	sys.path.insert(0, str(root_dir))

from potions import strength_potion as strength
from alchemy.elements import create_air as air
from elements import create_fire as fire

def lead_to_gold():
	return f"Recipe transmuting Lead to Gold: brew '{air()}' and '{strength()}' mixed with '{fire()}'"
