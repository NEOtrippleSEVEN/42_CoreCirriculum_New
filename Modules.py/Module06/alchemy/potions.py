import sys
from pathlib import Path

root_dir = str(Path(__file__).resolve().parent.parent)
if root_dir not in sys.path:
	sys.path.insert(0, str(root_dir))
from elements import create_fire as fire, create_water as water 
from alchemy.elements import create_air as air , create_earth as earth 

def healing_potion():
	return f"Healing potions brewed with '{earth()}' and '{air()}'"
def strength_potion () :
	return f"Strength potion brewed with '{fire()}' and '{water()}'"
