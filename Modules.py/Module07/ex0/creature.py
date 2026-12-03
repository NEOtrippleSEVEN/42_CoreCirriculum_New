"""Creature abstract base class and the Flameling/Aqua families."""
from abc import ABC, abstractmethod


class Creature(ABC):
    """Abstract base class shared by every creature card."""

    def __init__(self, name: str, creature_type: str) -> None:
        self.name = name
        self.type = creature_type

    @abstractmethod
    def attack(self) -> str:
        """Return a string describing this creature's attack."""
        raise NotImplementedError

    def describe(self) -> str:
        """Return the standard 'name is a type Creature' message."""
        return f"{self.name} is a {self.type} type Creature"


class Flameling(Creature):
    """Base form of the Fire family."""

    def __init__(self) -> None:
        super().__init__("Flameling", "Fire")

    def attack(self) -> str:
        return f"{self.name} uses Ember!"


class Pyrodon(Creature):
    """Evolved form of Flameling."""

    def __init__(self) -> None:
        super().__init__("Pyrodon", "Fire/Flying")

    def attack(self) -> str:
        return f"{self.name} uses Flamethrower!"


class Aquabub(Creature):
    """Base form of the Water family."""

    def __init__(self) -> None:
        super().__init__("Aquabub", "Water")

    def attack(self) -> str:
        return f"{self.name} uses Water Gun!"


class Torragon(Creature):
    """Evolved form of Aquabub."""

    def __init__(self) -> None:
        super().__init__("Torragon", "Water")

    def attack(self) -> str:
        return f"{self.name} uses Hydro Pump!"
