import sys

from config_parser import ConfigError, load_config


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1
    try:
        config = load_config(sys.argv[1])
    except ConfigError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(config)
    return 0


if __name__ == "__main__":
    main()
