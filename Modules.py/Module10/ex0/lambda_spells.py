#!/usr/bin/env python3
"""Exercise 0 -- Lambda Sanctum: mastering anonymous functions."""
from typing import Any

Artifact = dict[str, Any]
Mage = dict[str, Any]


def artifact_sorter(artifacts: list[Artifact]) -> list[Artifact]:
    """Sort magical artifacts by power, most powerful first."""
    return sorted(
        artifacts, key=lambda artifact: artifact["power"], reverse=True
    )


def power_filter(mages: list[Mage], min_power: int) -> list[Mage]:
    """Keep only mages whose power is at least ``min_power``."""
    return list(filter(lambda mage: mage["power"] >= min_power, mages))


def spell_transformer(spells: list[str]) -> list[str]:
    """Wrap every spell name in '* ... *' incantation marks."""
    return list(map(lambda spell: f"* {spell} *", spells))


def mage_stats(mages: list[Mage]) -> dict[str, Any]:
    """Compute the max, min, and average power across a list of mages."""
    strongest = max(mages, key=lambda mage: mage["power"])
    weakest = min(mages, key=lambda mage: mage["power"])
    total_power = sum(map(lambda mage: mage["power"], mages))
    return {
        "max_power": strongest["power"],
        "min_power": weakest["power"],
        "avg_power": round(total_power / len(mages), 2),
    }


def main() -> None:
    artifacts: list[Artifact] = [
        {"name": "Fire Staff", "power": 92, "type": "weapon"},
        {"name": "Crystal Orb", "power": 85, "type": "focus"},
    ]
    mages: list[Mage] = [
        {"name": "Alex", "power": 92, "element": "fire"},
        {"name": "Jordan", "power": 68, "element": "ice"},
        {"name": "Riley", "power": 75, "element": "lightning"},
    ]
    spells = ["fireball", "heal", "shield"]

    print("Testing artifact sorter...")
    first, second = artifact_sorter(artifacts)[:2]
    print(
        f"{first['name']} ({first['power']} power) comes before "
        f"{second['name']} ({second['power']} power)"
    )
    print()

    print("Testing power filter...")
    strong_mages = power_filter(mages, 70)
    names = ", ".join(mage["name"] for mage in strong_mages)
    print(f"Mages with power >= 70: {names}")
    print()

    print("Testing spell transformer...")
    print(" ".join(spell_transformer(spells)))
    print()

    print("Testing mage stats...")
    stats = mage_stats(mages)
    print(f"Max power: {stats['max_power']}")
    print(f"Min power: {stats['min_power']}")
    print(f"Avg power: {stats['avg_power']}")


if __name__ == "__main__":
    main()
