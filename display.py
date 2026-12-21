"""Terminal rendering of a maze."""

from mazegen import MazeGenerator

WALL_COLORS: tuple[int, ...] = (255, 208, 34, 99, 244, 130)
PATTERN_COLORS: tuple[int, ...] = (226, 213, 45, 120)
FLOOR_COLOR = 233
PATH_COLOR = 51
ENTRY_COLOR = 207
EXIT_COLOR = 196

FLOOR = 0
WALL = 1
PATTERN = 2
PATH = 3
ENTRY = 4
EXIT = 5


def render(
    generator: MazeGenerator,
    show_path: bool,
    wall_index: int,
    pattern_index: int,
) -> str:
    """Build an ANSI colored picture of the maze.

    Args:
        generator: A generated maze.
        show_path: Whether the shortest path must be drawn.
        wall_index: Index into WALL_COLORS.
        pattern_index: Index into PATTERN_COLORS.

    Returns:
        The multi-line string to print.
    """
    walls = generator.walls
    width, height = generator.width, generator.height
    pattern = generator.pattern_cells
    tiles = [[WALL] * (2 * width + 1) for _ in range(2 * height + 1)]

    for y in range(height):
        for x in range(width):
            gx, gy = 2 * x + 1, 2 * y + 1
            value = walls[y][x]
            if (x, y) in pattern:
                tiles[gy][gx] = PATTERN
                if (x + 1, y) in pattern:
                    tiles[gy][gx + 1] = PATTERN
                if (x, y + 1) in pattern:
                    tiles[gy + 1][gx] = PATTERN
                if ((x + 1, y) in pattern and (x, y + 1) in pattern
                        and (x + 1, y + 1) in pattern):
                    tiles[gy + 1][gx + 1] = PATTERN
                continue
            tiles[gy][gx] = FLOOR
            if not value & MazeGenerator.EAST:
                tiles[gy][gx + 1] = FLOOR
            if not value & MazeGenerator.SOUTH:
                tiles[gy + 1][gx] = FLOOR

    if show_path:
        cells = generator.path_cells()
        for (x, y), (nx, ny) in zip(cells, cells[1:]):
            tiles[2 * y + 1][2 * x + 1] = PATH
            tiles[y + ny + 1][x + nx + 1] = PATH
        lx, ly = cells[-1]
        tiles[2 * ly + 1][2 * lx + 1] = PATH

    ex, ey = generator.entry
    tiles[2 * ey + 1][2 * ex + 1] = ENTRY
    ox, oy = generator.exit_point
    tiles[2 * oy + 1][2 * ox + 1] = EXIT

    colors = {
        FLOOR: FLOOR_COLOR,
        WALL: WALL_COLORS[wall_index % len(WALL_COLORS)],
        PATTERN: PATTERN_COLORS[pattern_index % len(PATTERN_COLORS)],
        PATH: PATH_COLOR,
        ENTRY: ENTRY_COLOR,
        EXIT: EXIT_COLOR,
    }
    lines = []
    for row in tiles:
        cells_text = "".join(f"\033[48;5;{colors[tile]}m  " for tile in row)
        lines.append(cells_text + "\033[0m")
    return "\n".join(lines)
