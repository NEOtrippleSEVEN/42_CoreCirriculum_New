#!/usr/bin/env python3
"""Exercise 1 -- Higher Realm: functions that operate on other functions."""
from collections.abc import Callable

Spell = Callable[[str, int], str]
Condition = Callable[[str, int], bool]


def spell_combiner(
    spell1: Spell, spell2: Spell
) -> Callable[[str, int], tuple[str, str]]:
    """Combine two spells into one that casts both with the same args."""

    def combined(target: str, power: int) -> tuple[str, str]:
        return spell1(target, power), spell2(target, power)

    return combined


def power_amplifier(base_spell: Spell, multiplier: int) -> Spell:
    """Return a spell that multiplies power before casting the original."""

    def amplified(target: str, power: int) -> str:
        return base_spell(target, power * multiplier)

    return amplified


def conditional_caster(condition: Condition, spell: Spell) -> Spell:
    """Return a spell that only casts when condition(target, power) holds."""

    def guarded(target: str, power: int) -> str:
        if not condition(target, power):
            return "Spell fizzled"
        return spell(target, power)

    return guarded


def spell_sequence(spells: list[Spell]) -> Callable[[str, int], list[str]]:
    """Return a function that casts every spell, in order, on the same args."""

    def cast_all(target: str, power: int) -> list[str]:
        return [spell(target, power) for spell in spells]

    return cast_all


def fireball(target: str, power: int) -> str:
    return f"Fireball hits {target} for {power} damage"


def heal(target: str, power: int) -> str:
    return f"Heals {target} for {power} HP"


def measure(target: str, power: int) -> str:
    return str(power)


def main() -> None:
    print("Testing spell combiner...")
    combined = spell_combiner(fireball, heal)
    fireball_result, heal_result = combined("Dragon", 20)
    print(
        "Combined spell result: "
        f"{fireball_result.split(' for')[0]}, {heal_result.split(' for')[0]}"
    )
    print()

    print("Testing power amplifier...")
    mega_measure = power_amplifier(measure, 3)
    print(
        f"Original: {measure('Dragon', 10)}, "
        f"Amplified: {mega_measure('Dragon', 10)}"
    )
    print()

    print("Testing conditional caster...")
    only_if_strong = conditional_caster(
        lambda target, power: power >= 15, fireball
    )
    print(only_if_strong("Goblin", 20))
    print(only_if_strong("Goblin", 5))
    print()

    print("Testing spell sequence...")
    combo = spell_sequence([fireball, heal])
    for line in combo("Golem", 12):
        print(line)


if __name__ == "__main__":
    main()
