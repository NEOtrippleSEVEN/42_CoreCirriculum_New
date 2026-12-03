"""Strategy pattern: how a Creature behaves during a tournament fight."""
from abc import ABC, abstractmethod

from ex0.creature import Creature
from ex1.capability import HealCapability, TransformCapability

from .errors import InvalidStrategyError


class BattleStrategy(ABC):
    """Encapsulates one way of fighting, independent of any Creature."""

    @abstractmethod
    def is_valid(self, creature: Creature) -> bool:
        """Return whether ``creature`` is suitable for this strategy."""
        raise NotImplementedError

    @abstractmethod
    def act(self, creature: Creature) -> None:
        """Perform this strategy's action(s) for ``creature``.

        Raises InvalidStrategyError if the Creature is not suitable.
        """
        raise NotImplementedError


class NormalStrategy(BattleStrategy):
    """Suitable for any Creature: a single attack."""

    def is_valid(self, creature: Creature) -> bool:
        return True

    def act(self, creature: Creature) -> None:
        print(creature.attack())


class AggressiveStrategy(BattleStrategy):
    """Suitable for Creature with TransformCapability."""

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, TransformCapability)

    def act(self, creature: Creature) -> None:
        if not isinstance(creature, TransformCapability):
            raise InvalidStrategyError(
                f"Invalid Creature '{creature.name}' "
                "for this aggressive strategy"
            )
        print(creature.transform())
        print(creature.attack())
        print(creature.revert())


class DefensiveStrategy(BattleStrategy):
    """Suitable for Creature with HealCapability."""

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, HealCapability)

    def act(self, creature: Creature) -> None:
        if not isinstance(creature, HealCapability):
            raise InvalidStrategyError(
                f"Invalid Creature '{creature.name}' "
                "for this defensive strategy"
            )
        print(creature.attack())
        print(creature.heal())
