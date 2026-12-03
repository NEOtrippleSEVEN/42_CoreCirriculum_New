from .dark_spellbook import dark_spell_allowed_ingredients

def validate_ingredients(ingredients: str) -> str:
	allowed = dark_spell_allowed_ingredients()
	words = ingredients.lower()
	is_valid = any(item in words for item in allowed)

	status_keyword = "VALID" if is_valid else "INVALID"
	return f"{ingredients} - {status_keyword}"