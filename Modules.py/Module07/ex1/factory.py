"""Factories that produce the capability-equipped families."""
from ex0 import CreatureFactory

from .beast_creature import Morphagon, Shiftling
from .grass_creature import Bloomelle, Sproutling


class HealingCreatureFactory(CreatureFactory):
    """Produces the Sproutling -> Bloomelle (healing) family."""

    def create_base(self) -> Sproutling:
        return Sproutling()

    def create_evolved(self) -> Bloomelle:
        return Bloomelle()


class TransformCreatureFactory(CreatureFactory):
    """Produces the Shiftling -> Morphagon (transforming) family."""

    def create_base(self) -> Shiftling:
        return Shiftling()

    def create_evolved(self) -> Morphagon:
        return Morphagon()
