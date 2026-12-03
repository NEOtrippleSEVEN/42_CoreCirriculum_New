#!/usr/bin/env python3
"""Command-line entry point for the A-Maze-ing project.

Usage:
    python3 a_maze_ing.py config.txt

Reads a configuration file, generates a maze (either a perfect maze or a
fully connected, loop-rich "Pac-Man" board, depending on the PERFECT
key), writes it to the configured output file, then opens an interactive
terminal view of the result.
"""

from __future__ import annotations

import sys

from ascii_display import run_interactive_display
from config_parser import Config, ConfigError, parse_config
from mazegen import MazeGenerationError, MazeGenerator
from output_writer import write_output_file


def _build_generator(config: Config) -> MazeGenerator:
    """Build a MazeGenerator from a validated Config."""
    return MazeGenerator(
        width=config.width,
        height=config.height,
        entry=config.entry,
        exit=config.exit,
        perfect=config.perfect,
        seed=config.seed,
        algorithm=config.algorithm,
    )


def main(argv: list[str]) -> int:
    """Run the full program. Returns the process exit code.

    Args:
        argv: Command-line arguments, without the program name (i.e.
            ``sys.argv[1:]``).
    """
    if len(argv) != 1:
        print("Usage: python3 a_maze_ing.py <config_file>", file=sys.stderr)
        return 1
    config_path = argv[0]

    try:
        config = parse_config(config_path)
    except ConfigError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    try:
        generator = _build_generator(config)
        generator.generate()
    except MazeGenerationError as exc:
        print(f"Error: could not generate the maze: {exc}", file=sys.stderr)
        return 1

    for message in generator.warnings:
        print(f"Note: {message}")

    try:
        write_output_file(config.output_file, generator)
    except OSError as exc:
        print(
            f"Error: could not write {config.output_file}: {exc}",
            file=sys.stderr,
        )
        return 1

    print(f"Maze written to {config.output_file}")
    print(
        f"Seed used: {generator.seed}  "
        f"(add SEED={generator.seed} to your config file "
        f"to reproduce this maze)"
    )

    def rewrite_output(regenerated: MazeGenerator) -> None:
        """Keep the output file in sync with the maze shown on screen."""
        write_output_file(config.output_file, regenerated)

    try:
        run_interactive_display(generator, on_regenerate=rewrite_output)
    except KeyboardInterrupt:
        print("\nInterrupted, bye!")

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
