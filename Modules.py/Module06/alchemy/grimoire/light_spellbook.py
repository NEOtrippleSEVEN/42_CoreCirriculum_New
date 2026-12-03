import sys
from pathlib import Path

root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) is not sys.path:
	sys.path.insert(0, root_dir)

def light_spell_allowed_ingredients():
	ingredients = [
		"earth, ",
		"air, ",
		"fire, ",
		"water",
	]
	return ingredients

def light_spell_record(spell_name: str, ingredients: str)->str:
	from .light_validator import validate_ingredients

	status = validate_ingredients(ingredients)
	return f"Spell recorded: {spell_name} ({status})"


	
	


