#!/usr/bin/env python3
"""Tournament script: exercises the ex2 Abstract Strategy package."""
from itertools import combinations

from ex0 import AquaFactory, CreatureFactory, FlameFactory
from ex1 import HealingCreatureFactory, TransformCreatureFactory
from ex2 import (
    AggressiveStrategy,
    BattleStrategy,
    DefensiveStrategy,
    InvalidStrategyError,
    NormalStrategy,
)

Opponent = tuple[CreatureFactory, BattleStrategy]


def battle(opponents: list[Opponent]) -> None:
    """Make every opponent fight every other opponent exactly once."""
    print("*** Tournament ***")
    print(f"{len(opponents)} opponents involved")
    print()

    fighters = [
        (factory.create_base(), strategy) for factory, strategy in opponents
    ]

    for (creature1, strategy1), (creature2, strategy2) in combinations(
        fighters, 2
    ):
        print("* Battle *")
        print(creature1.describe())
        print(" vs.")
        print(creature2.describe())
        print(" now fight!")
        try:
            strategy1.act(creature1)
            strategy2.act(creature2)
        except InvalidStrategyError as error:
            print(f"Battle error, aborting tournament: {error}")
            return
        print()


def main() -> None:
    normal = NormalStrategy()
    aggressive = AggressiveStrategy()
    defensive = DefensiveStrategy()

    print("Tournament 0 (basic)")
    battle([
        (FlameFactory(), normal),
        (HealingCreatureFactory(), defensive),
    ])
    print()

    print("Tournament 1 (error)")
    battle([
        (FlameFactory(), aggressive),
        (HealingCreatureFactory(), defensive),
    ])
    print()

    print("Tournament 2 (multiple)")
    battle([
        (AquaFactory(), normal),
        (HealingCreatureFactory(), defensive),
        (TransformCreatureFactory(), aggressive),
    ])


if __name__ == "__main__":
    main()
