#!/usr/bin/env python3
"""Exercise 4 -- Master's Tower: decorators and @staticmethod."""
import time
from collections.abc import Callable
from functools import wraps
from typing import Any


def spell_timer(func: Callable[..., str]) -> Callable[..., str]:
    """Print how long ``func`` took to run, then return its result."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> str:
        print(f"Casting {func.__name__}...")
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"Spell completed in {elapsed:.3f} seconds")
        return result

    return wrapper


def power_validator(
    min_power: int,
) -> Callable[[Callable[..., str]], Callable[..., str]]:
    """Decorator factory: reject calls whose power is below min_power."""

    def decorator(func: Callable[..., str]) -> Callable[..., str]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> str:
            power = kwargs.get("power", args[-1] if args else 0)
            if power < min_power:
                return "Insufficient power for this spell"
            return func(*args, **kwargs)

        return wrapper

    return decorator


def retry_spell(
    max_attempts: int,
) -> Callable[[Callable[..., str]], Callable[..., str]]:
    """Decorator factory: retry a failing spell up to max_attempts times."""

    def decorator(func: Callable[..., str]) -> Callable[..., str]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> str:
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    if attempt < max_attempts:
                        print(
                            "Spell failed, retrying... "
                            f"(attempt {attempt}/{max_attempts})"
                        )
            return f"Spell casting failed after {max_attempts} attempts"

        return wrapper

    return decorator


class MageGuild:
    """Demonstrates @staticmethod alongside a decorated instance method."""

    @staticmethod
    def validate_mage_name(name: str) -> bool:
        """A valid mage name is 3+ characters of letters and spaces only."""
        return len(name) >= 3 and all(
            char.isalpha() or char.isspace() for char in name
        )

    @power_validator(min_power=10)
    def cast_spell(self, spell_name: str, power: int) -> str:
        return f"Successfully cast {spell_name} with {power} power"


@spell_timer
def fireball() -> str:
    time.sleep(0.1)
    return "Fireball cast!"


@retry_spell(3)
def cursed_spell() -> str:
    raise RuntimeError("The spell backfires")


@retry_spell(3)
def orc_spell() -> str:
    return "Waaaaaaagh spelled !"


@power_validator(min_power=10)
def spark(target: str, power: int) -> str:
    return f"{target} zapped with {power} power"


def main() -> None:
    print("Testing spell timer...")
    result = fireball()
    print(f"Result: {result}")
    print()

    print("Testing retrying spell...")
    print(cursed_spell())
    print(orc_spell())
    print()

    print("Testing power validator...")
    print(spark("Goblin", 15))
    print(spark("Goblin", 5))
    print()

    print("Testing MageGuild...")
    print(MageGuild.validate_mage_name("Gandalf"))
    print(MageGuild.validate_mage_name("Jo"))
    mage = MageGuild()
    print(mage.cast_spell("Lightning", 15))
    print(mage.cast_spell("Spark", 5))


if __name__ == "__main__":
    main()
