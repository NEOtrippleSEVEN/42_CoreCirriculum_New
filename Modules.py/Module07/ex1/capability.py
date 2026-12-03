"""Capability abstract classes.

These are deliberately NOT subclasses of ``Creature``: capabilities are
independent traits that may, one day, be mixed into things that are not
creatures at all. Concrete creatures combine a capability with
``Creature`` through multiple inheritance instead.
"""
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ex0.creature import Creature


class HealCapability(ABC):
    """Grants the ability to restore health."""

    @abstractmethod
    def heal(self, target: Optional["Creature"] = None) -> str:
        """Return a string describing the healing action performed."""
        raise NotImplementedError


class TransformCapability(ABC):
    """Grants the ability to shift into another battle form and back."""

    @abstractmethod
    def transform(self) -> str:
        """Enter the transformed state and describe it."""
        raise NotImplementedError

    @abstractmethod
    def revert(self) -> str:
        """Leave the transformed state and describe it."""
        raise NotImplementedError
