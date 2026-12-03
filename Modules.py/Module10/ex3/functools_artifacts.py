#!/usr/bin/env python3
"""Exercise 3 -- Ancient Library: functools treasures (reduce, partial,
lru_cache, singledispatch)."""
import operator
from collections.abc import Callable
from functools import lru_cache, partial, reduce, singledispatch
from typing import Any

Reducer = Callable[[int, int], int]

OPERATIONS: dict[str, Reducer] = {
    "add": operator.add,
    "multiply": operator.mul,
    "max": max,
    "min": min,
}


def spell_reducer(spells: list[int], operation: str) -> int:
    """Reduce a list of spell powers into a single value."""
    if not spells:
        return 0
    if operation not in OPERATIONS:
        raise ValueError(f"Unknown operation: {operation}")
    return reduce(OPERATIONS[operation], spells)


def base_enchantment(power: int, element: str, target: str) -> str:
    """The full-featured enchantment every partial version specializes."""
    return f"{target} is enchanted with {power} {element} power"


def partial_enchanter(
    enchantment: Callable[[int, str, str], str],
) -> dict[str, Callable[[str], str]]:
    """Create 3 element-specialized enchantments, each power=50 fixed."""
    elements = ["fire", "ice", "lightning"]
    return {
        element: partial(enchantment, 50, element) for element in elements
    }


@lru_cache(maxsize=None)
def memoized_fibonacci(n: int) -> int:
    """Return the nth Fibonacci number, caching every result computed."""
    if n < 2:
        return n
    return memoized_fibonacci(n - 1) + memoized_fibonacci(n - 2)


@singledispatch
def _cast(spell: object) -> str:
    """Fallback: handle any spell type nobody registered for."""
    return "Unknown spell type"


@_cast.register
def _cast_damage(spell: int) -> str:
    return f"{spell} damage"


@_cast.register
def _cast_enchantment(spell: str) -> str:
    return spell


@_cast.register
def _cast_multi(spell: list) -> str:  # type: ignore[type-arg]
    return f"{len(spell)} spells"


def spell_dispatcher() -> Callable[[Any], str]:
    """Return a single-dispatch spell caster: behaviour varies by type."""
    return _cast


def main() -> None:
    print("Testing spell reducer...")
    spell_powers = [10, 20, 30, 40]
    print(f"Sum: {spell_reducer(spell_powers, 'add')}")
    print(f"Product: {spell_reducer(spell_powers, 'multiply')}")
    print(f"Max: {spell_reducer(spell_powers, 'max')}")
    print()

    print("Testing memoized fibonacci...")
    for n in (0, 1, 10, 15):
        print(f"Fib({n}): {memoized_fibonacci(n)}")
    print()

    print("Testing spell dispatcher...")
    cast = spell_dispatcher()
    print(f"Damage spell: {cast(42)}")
    print(f"Enchantment: {cast('fireball')}")
    print(f"Multi-cast: {cast([1, 2, 3])}")
    print(cast(3.14))
    print()

    print("Testing partial enchanter...")
    enchant = partial_enchanter(base_enchantment)
    print(enchant["fire"]("Sword"))
    print(enchant["ice"]("Shield"))
    print(f"Cache info: {memoized_fibonacci.cache_info()}")


if __name__ == "__main__":
    main()
