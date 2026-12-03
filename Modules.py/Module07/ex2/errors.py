"""Dedicated exception for the Strategy pattern."""


class InvalidStrategyError(Exception):
    """Raised when a BattleStrategy.act() is called on an unfit Creature."""
