"""The Grass/Fairy family: Creature + HealCapability."""
from typing import Optional

from ex0.creature import Creature

from .capability import HealCapability


class Sproutling(Creature, HealCapability):
    """Base form of the healing family."""

    def __init__(self) -> None:
        super().__init__("Sproutling", "Grass")

    def attack(self) -> str:
        return f"{self.name} uses Vine Whip!"

    def heal(self, target: Optional[Creature] = None) -> str:
        return f"{self.name} heals itself for a small amount"


class Bloomelle(Creature, HealCapability):
    """Evolved form of the healing family."""

    def __init__(self) -> None:
        super().__init__("Bloomelle", "Grass/Fairy")

    def attack(self) -> str:
        return f"{self.name} uses Petal Dance!"

    def heal(self, target: Optional[Creature] = None) -> str:
        return f"{self.name} heals itself and others for a large amount"
