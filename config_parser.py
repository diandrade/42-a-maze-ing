from dataclasses import dataclass

MANDATORY_KEYS = (
    "WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT",
)


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class MazeConfig:
    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None


def read_pairs(path: str) -> dict[str, str]:
    pairs: dict[str, str] = {}
    try:
        with open(path, encoding="utf-8") as file:
            for number, raw in enumerate(file, start=1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                key, separator, value = line.partition("=")
                key, value = key.strip(), value.strip()
                if not separator or not key or not value:
                    raise ConfigError(f"Line {number}: expected KEY=VALUE")
                if key in pairs:
                    raise ConfigError(f"Line {number}: duplicate key {key}")
                pairs[key] = value
    except (OSError, UnicodeDecodeError) as error:
        raise ConfigError(f"Cannot read '{path}': {error}") from error
    return pairs


def parse_int(key: str, value: str) -> int:
    try:
        return int(value)
    except ValueError:
        raise ConfigError(f"{key}: '{value}' is not an integer") from None


def parse_point(key: str, value: str) -> tuple[int, int]:
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key}: expected x,y but got '{value}'")
    return parse_int(key, parts[0]), parse_int(key, parts[1])


def parse_bool(key: str, value: str) -> bool:
    options = {"true": True, "false": False}
    if value.lower() not in options:
        raise ConfigError(f"{key}: expected True or False, got '{value}'")
    return options[value.lower()]


def load_config(path: str) -> MazeConfig:
    pairs = read_pairs(path)
    missing = [key for key in MANDATORY_KEYS if key not in pairs]
    if missing:
        raise ConfigError(f"Missing keys: {', '.join(missing)}")

    seed = pairs.get("SEED")
    config = MazeConfig(
        width=parse_int("WIDTH", pairs["WIDTH"]),
        height=parse_int("HEIGHT", pairs["HEIGHT"]),
        entry=parse_point("ENTRY", pairs["ENTRY"]),
        exit=parse_point("EXIT", pairs["EXIT"]),
        output_file=pairs["OUTPUT_FILE"],
        perfect=parse_bool("PERFECT", pairs["PERFECT"]),
        seed=None if seed is None else parse_int("SEED", seed),
    )

    if config.width <= 0 or config.height <= 0:
        raise ConfigError("WIDTH and HEIGHT must be positive")
    for name, (x, y) in (("ENTRY", config.entry), ("EXIT", config.exit)):
        if not (0 <= x < config.width and 0 <= y < config.height):
            raise ConfigError(f"{name} ({x},{y}) is outside the maze")
    if config.entry == config.exit:
        raise ConfigError("ENTRY and EXIT must be different")
    return config
