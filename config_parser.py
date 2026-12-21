"""Leitura e validação do arquivo de configuração do A-Maze-ing."""

import sys
from dataclasses import dataclass

from mazegen import MazeGenerator

REQUIRED = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")


class ConfigError(Exception):
    """Erro encontrado na configuração."""


@dataclass
class MazeConfig:
    """Configuração já convertida e validada."""

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None
    algorithm: str = "dfs"


def read_pairs(filename: str) -> dict[str, str]:
    """Lê as linhas KEY=VALUE, ignorando comentários e linhas vazias."""
    pairs: dict[str, str] = {}
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for number, line in enumerate(file, start=1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                key, separator, value = line.partition("=")
                key, value = key.strip(), value.strip()
                if not separator or not key or not value:
                    raise ConfigError(f"linha {number}: use KEY=VALUE")
                if key in pairs:
                    raise ConfigError(f"linha {number}: {key} repetida")
                pairs[key] = value
    except (OSError, UnicodeDecodeError) as error:
        raise ConfigError(f"não foi possível ler: {error}") from error
    return pairs


def to_int(key: str, value: str) -> int:
    """Converte um texto para inteiro."""
    try:
        return int(value)
    except ValueError:
        raise ConfigError(f"{key} deve ser um número inteiro") from None


def to_point(key: str, value: str, width: int, height: int) -> tuple[int, int]:
    """Converte 'x,y' e confere se o ponto está dentro do labirinto."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key} deve estar no formato x,y")
    x, y = to_int(key, parts[0]), to_int(key, parts[1])
    if not (0 <= x < width and 0 <= y < height):
        raise ConfigError(f"{key} está fora do labirinto")
    return x, y


def load_config(filename: str) -> MazeConfig:
    """Carrega e valida a configuração.

    Raises:
        ConfigError: se o arquivo ou algum valor for inválido.
    """
    pairs = read_pairs(filename)

    missing = [key for key in REQUIRED if key not in pairs]
    if missing:
        raise ConfigError(f"chaves ausentes: {', '.join(missing)}")

    width = to_int("WIDTH", pairs["WIDTH"])
    height = to_int("HEIGHT", pairs["HEIGHT"])
    if width <= 0 or height <= 0:
        raise ConfigError("WIDTH e HEIGHT devem ser maiores que zero")

    entry = to_point("ENTRY", pairs["ENTRY"], width, height)
    exit_point = to_point("EXIT", pairs["EXIT"], width, height)
    if entry == exit_point:
        raise ConfigError("ENTRY e EXIT devem ser diferentes")

    perfect = pairs["PERFECT"].lower()
    if perfect not in ("true", "false"):
        raise ConfigError("PERFECT deve ser True ou False")

    seed = to_int("SEED", pairs["SEED"]) if "SEED" in pairs else None

    algorithm = pairs.get("ALGORITHM", "dfs").lower()
    if algorithm not in MazeGenerator.ALGORITHMS:
        raise ConfigError(
            "ALGORITHM deve ser: " + ", ".join(MazeGenerator.ALGORITHMS)
        )

    return MazeConfig(width, height, entry, exit_point,
                      pairs["OUTPUT_FILE"], perfect == "true", seed,
                      algorithm)


def main() -> int:
    """Testa o parser pela linha de comando."""
    if len(sys.argv) != 2:
        print("Uso: python3 config_parser.py config.txt", file=sys.stderr)
        return 1
    try:
        print(load_config(sys.argv[1]))
    except ConfigError as error:
        print(f"Erro de configuração: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
