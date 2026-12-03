"""Abstract Factory pattern: one factory per Creature family."""
from abc import ABC, abstractmethod

from .creature import Aquabub, Creature, Flameling, Pyrodon, Torragon


class CreatureFactory(ABC):
    """Abstract factory able to create a base and an evolved Creature."""

    @abstractmethod
    def create_base(self) -> Creature:
        """Return a freshly built base-form Creature."""
        raise NotImplementedError

    @abstractmethod
    def create_evolved(self) -> Creature:
        """Return a freshly built evolved-form Creature."""
        raise NotImplementedError


class FlameFactory(CreatureFactory):
    """Produces the Flameling -> Pyrodon family."""

    def create_base(self) -> Creature:
        return Flameling()

    def create_evolved(self) -> Creature:
        return Pyrodon()


class AquaFactory(CreatureFactory):
    """Produces the Aquabub -> Torragon family."""

    def create_base(self) -> Creature:
        return Aquabub()

    def create_evolved(self) -> Creature:
        return Torragon()
