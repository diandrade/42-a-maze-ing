"""A-Maze-ing: maze generator with a terminal interface."""

import random
import sys

from config_parser import ConfigError, MazeConfig, load_config
from display import PATTERN_COLORS, WALL_COLORS, render
from mazegen import MazeGenerator

MENU = (
    "=== A-Maze-ing ===",
    "1. Re-generate a new maze",
    "2. Show / Hide the shortest path",
    "3. Rotate the wall colours",
    "4. Quit",
    "5. Switch the generation algorithm",
    "6. Rotate the '42' colour",
)


def save_output(generator: MazeGenerator, filename: str) -> str | None:
    """Write the maze to a file.

    Returns:
        An error message, or None when the file was written.
    """
    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write(generator.to_output())
    except OSError as error:
        return f"cannot write {filename}: {error}"
    return None


def clear_screen() -> None:
    """Clear the terminal when it is interactive."""
    if sys.stdout.isatty():
        print("\033[H\033[2J", end="")


def build_generator(config: MazeConfig) -> MazeGenerator:
    """Create a generator from a validated configuration."""
    return MazeGenerator(
        width=config.width,
        height=config.height,
        entry=config.entry,
        exit_point=config.exit,
        perfect=config.perfect,
        seed=config.seed,
        algorithm=config.algorithm,
    )


def next_algorithm(current: str) -> str:
    """Return the algorithm that follows the current one."""
    names = MazeGenerator.ALGORITHMS
    return names[(names.index(current) + 1) % len(names)]


def run(config: MazeConfig) -> int:
    """Generate the maze and run the interactive loop."""
    generator = build_generator(config)
    generator.generate()

    status: list[str] = []
    if generator.pattern_error:
        print(f"Error: {generator.pattern_error}", file=sys.stderr)
        status.append(generator.pattern_error)
    failure = save_output(generator, config.output_file)
    if failure:
        print(f"Error: {failure}", file=sys.stderr)
        status.append(failure)

    show_path = True
    wall_index = 0
    pattern_index = 0
    mode = "perfect" if config.perfect else "loops, no dead-ends"

    while True:
        clear_screen()
        print(render(generator, show_path, wall_index, pattern_index))
        print(f"Seed: {generator.seed} | Algorithm: {generator.algorithm}"
              f" | Mode: {mode} | Shortest path: {len(generator.solution)}")
        for message in status:
            print(f"! {message}")
        print("\n".join(MENU))
        status = []
        try:
            choice = input("Choice? (1-6): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if choice in ("4", "q"):
            return 0
        if choice == "2":
            show_path = not show_path
        elif choice == "3":
            wall_index = (wall_index + 1) % len(WALL_COLORS)
        elif choice == "6":
            pattern_index = (pattern_index + 1) % len(PATTERN_COLORS)
        elif choice in ("1", "5"):
            if choice == "5":
                generator.algorithm = next_algorithm(generator.algorithm)
            generator.seed = random.randrange(2 ** 32)
            generator.generate()
            failure = save_output(generator, config.output_file)
            if failure:
                status.append(failure)
        else:
            status.append(f"Invalid choice: '{choice}'")


def main() -> int:
    """Entry point: python3 a_maze_ing.py config.txt."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    try:
        return run(load_config(sys.argv[1]))
    except ConfigError as error:
        print(f"Configuration error: {error}", file=sys.stderr)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
    except Exception as error:
        print(f"Unexpected error: {error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
