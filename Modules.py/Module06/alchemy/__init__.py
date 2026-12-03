"""
Will contain anything useful to partially import /alchemy module
see `ft_alembic_4.py`
"""



from alchemy.elements import create_air

from alchemy.potions import healing_potion as heal
from alchemy.potions import strength_potion 

from alchemy.transmutation.recipes import lead_to_gold 

from alchemy import grimoire 

__all__ = [
	"create_air", 
	"strength_potion", 
	heal, 
	"lead_to_gold",
	"grimoire"
	]


