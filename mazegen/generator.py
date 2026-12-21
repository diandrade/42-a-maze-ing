"""Reusable maze generation module."""

import random
from collections import deque

Cell = tuple[int, int]


class MazeGenerator:
    """Generate mazes stored as a grid of wall bitmasks.

    Every cell is an integer in which a set bit means a closed wall:
    bit 0 = North, bit 1 = East, bit 2 = South, bit 3 = West.
    Coordinates are (x, y) with (0, 0) at the top-left corner.

    Args:
        width: Number of columns.
        height: Number of rows.
        entry: Entry cell (x, y).
        exit_point: Exit cell (x, y). Defaults to the bottom-right cell.
        perfect: True for a single path between any two cells, False
            for a loop-rich board without dead-ends (Pac-Man like).
        seed: Seed for reproducible mazes. Random when None.
        algorithm: "dfs" (recursive backtracker) or "prim".

    Raises:
        ValueError: If any parameter is invalid.
    """

    NORTH = 1
    EAST = 2
    SOUTH = 4
    WEST = 8
    DIRECTIONS: dict[str, tuple[int, int, int, int]] = {
        "N": (0, -1, 1, 4),
        "E": (1, 0, 2, 8),
        "S": (0, 1, 4, 1),
        "W": (-1, 0, 8, 2),
    }
    ALGORITHMS: tuple[str, ...] = ("dfs", "prim")
    PATTERN: tuple[str, ...] = (
        "X.X.XXX",
        "X.X...X",
        "XXX.XXX",
        "..X.X..",
        "..X.XXX",
    )
    PATTERN_MIN_WIDTH = 9
    PATTERN_MIN_HEIGHT = 7

    def __init__(
        self,
        width: int,
        height: int,
        entry: Cell = (0, 0),
        exit_point: Cell | None = None,
        perfect: bool = True,
        seed: int | None = None,
        algorithm: str = "dfs",
    ) -> None:
        """Validate the parameters and prepare an empty maze."""
        if width < 1 or height < 1 or width * height < 2:
            raise ValueError("the maze needs at least two cells")
        if algorithm not in self.ALGORITHMS:
            raise ValueError(
                f"unknown algorithm '{algorithm}' "
                f"(choose from {', '.join(self.ALGORITHMS)})"
            )
        if exit_point is None:
            exit_point = (width - 1, height - 1)
        self.width = width
        self.height = height
        self.entry = entry
        self.exit_point = exit_point
        self.perfect = perfect
        self.algorithm = algorithm
        self.seed: int = (
            seed if seed is not None else random.randrange(2 ** 32)
        )
        for name, point in (("entry", entry), ("exit", exit_point)):
            if not self._inside(point):
                raise ValueError(f"{name} is outside the maze")
        if entry == exit_point:
            raise ValueError("entry and exit must be different")
        self.pattern_cells: frozenset[Cell] = frozenset()
        self.pattern_error: str | None = None
        self._place_pattern()
        for name, point in (("entry", entry), ("exit", exit_point)):
            if point in self.pattern_cells:
                raise ValueError(f"{name} is inside the '42' pattern")
        self._walls: list[list[int]] = [
            [15] * width for _ in range(height)
        ]
        self.solution: list[str] = []

    @property
    def walls(self) -> list[list[int]]:
        """Return a copy of the wall grid, indexed as walls[y][x]."""
        return [row[:] for row in self._walls]

    def generate(self) -> None:
        """Generate the maze and compute the shortest solution."""
        rng = random.Random(self.seed)
        self._walls = [[15] * self.width for _ in range(self.height)]
        if self.algorithm == "prim":
            self._carve_prim(rng)
        else:
            self._carve_dfs(rng)
        if not self.perfect:
            self._braid(rng)
            self._ensure_loops(rng, 2)
        self.solution = self._solve()

    def to_hex_rows(self) -> list[str]:
        """Return one hexadecimal string per row of the maze."""
        return ["".join(f"{value:X}" for value in row)
                for row in self._walls]

    def to_output(self) -> str:
        """Return the content of the output file."""
        lines = self.to_hex_rows()
        lines.append("")
        lines.append(f"{self.entry[0]},{self.entry[1]}")
        lines.append(f"{self.exit_point[0]},{self.exit_point[1]}")
        lines.append("".join(self.solution))
        return "\n".join(lines) + "\n"

    def path_cells(self) -> list[Cell]:
        """Return the cells of the solution, from entry to exit."""
        cells = [self.entry]
        x, y = self.entry
        for letter in self.solution:
            dx, dy = self.DIRECTIONS[letter][:2]
            x, y = x + dx, y + dy
            cells.append((x, y))
        return cells

    def _inside(self, point: Cell) -> bool:
        """Tell whether a cell is inside the maze bounds."""
        return 0 <= point[0] < self.width and 0 <= point[1] < self.height

    def _place_pattern(self) -> None:
        """Draw the '42' pattern with fully closed cells, if it fits."""
        if (self.width < self.PATTERN_MIN_WIDTH
                or self.height < self.PATTERN_MIN_HEIGHT):
            self.pattern_error = (
                "'42' pattern omitted: the maze must be at least "
                f"{self.PATTERN_MIN_WIDTH}x{self.PATTERN_MIN_HEIGHT}"
            )
            return
        x0 = self.width // 2 - 3
        y0 = self.height // 2 - 2
        cells: set[Cell] = set()
        for dy, row in enumerate(self.PATTERN):
            for dx, char in enumerate(row):
                if char == "X":
                    cells.add((x0 + dx, y0 + dy))
        self.pattern_cells = frozenset(cells)

    def _step(self, cell: Cell, letter: str) -> Cell | None:
        """Return the neighbour of a cell in a direction, if inside."""
        dx, dy = self.DIRECTIONS[letter][:2]
        neighbour = (cell[0] + dx, cell[1] + dy)
        return neighbour if self._inside(neighbour) else None

    def _open(self, cell: Cell, letter: str) -> None:
        """Remove the wall between a cell and its neighbour."""
        dx, dy, bit, opposite = self.DIRECTIONS[letter]
        x, y = cell
        self._walls[y][x] &= 15 ^ bit
        self._walls[y + dy][x + dx] &= 15 ^ opposite

    def _close(self, cell: Cell, letter: str) -> None:
        """Rebuild the wall between a cell and its neighbour."""
        dx, dy, bit, opposite = self.DIRECTIONS[letter]
        x, y = cell
        self._walls[y][x] |= bit
        self._walls[y + dy][x + dx] |= opposite

    def _free_neighbours(self, cell: Cell) -> list[tuple[str, Cell]]:
        """List the neighbours of a cell that are not in the pattern."""
        result: list[tuple[str, Cell]] = []
        for letter in self.DIRECTIONS:
            neighbour = self._step(cell, letter)
            if neighbour is not None and neighbour not in self.pattern_cells:
                result.append((letter, neighbour))
        return result

    def _start_cell(self) -> Cell:
        """Return the cell where the carving starts."""
        return self.entry

    def _check_connected(self, visited: set[Cell]) -> None:
        """Ensure that every non-pattern cell has been reached."""
        expected = self.width * self.height - len(self.pattern_cells)
        if len(visited) != expected:
            raise ValueError("the maze cannot be fully connected")

    def _carve_dfs(self, rng: random.Random) -> None:
        """Carve a spanning tree with the recursive backtracker."""
        start = self._start_cell()
        visited: set[Cell] = {start}
        stack: list[Cell] = [start]
        while stack:
            cell = stack[-1]
            options = [
                (letter, neighbour)
                for letter, neighbour in self._free_neighbours(cell)
                if neighbour not in visited
            ]
            if not options:
                stack.pop()
                continue
            letter, neighbour = rng.choice(options)
            self._open(cell, letter)
            visited.add(neighbour)
            stack.append(neighbour)
        self._check_connected(visited)

    def _carve_prim(self, rng: random.Random) -> None:
        """Carve a spanning tree with the randomized Prim algorithm."""
        start = self._start_cell()
        visited: set[Cell] = {start}
        frontier: list[tuple[Cell, str]] = [
            (start, letter) for letter, _ in self._free_neighbours(start)
        ]
        while frontier:
            index = rng.randrange(len(frontier))
            frontier[index], frontier[-1] = frontier[-1], frontier[index]
            cell, letter = frontier.pop()
            neighbour = self._step(cell, letter)
            if neighbour is None or neighbour in visited:
                continue
            self._open(cell, letter)
            visited.add(neighbour)
            for next_letter, other in self._free_neighbours(neighbour):
                if other not in visited:
                    frontier.append((neighbour, next_letter))
        self._check_connected(visited)

    def _open_count(self, cell: Cell) -> int:
        """Count the open sides of a cell."""
        value = self._walls[cell[1]][cell[0]]
        return 4 - bin(value).count("1")

    def _block_is_open(self, left: int, top: int) -> bool:
        """Tell whether a 3x3 block has no wall inside."""
        for dy in range(3):
            for dx in range(3):
                value = self._walls[top + dy][left + dx]
                if dx < 2 and value & self.EAST:
                    return False
                if dy < 2 and value & self.SOUTH:
                    return False
        return True

    def _makes_open_area(self, first: Cell, second: Cell) -> bool:
        """Tell whether the passage creates a 3x3 open area."""
        low_x = min(first[0], second[0])
        high_x = max(first[0], second[0])
        low_y = min(first[1], second[1])
        high_y = max(first[1], second[1])
        for left in range(max(0, high_x - 2),
                          min(low_x, self.width - 3) + 1):
            for top in range(max(0, high_y - 2),
                             min(low_y, self.height - 3) + 1):
                if self._block_is_open(left, top):
                    return True
        return False

    def _braid(self, rng: random.Random) -> None:
        """Remove dead-ends by opening walls, creating loops."""
        cells = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in self.pattern_cells
        ]
        rng.shuffle(cells)
        for cell in cells:
            if self._open_count(cell) != 1:
                continue
            value = self._walls[cell[1]][cell[0]]
            candidates = [
                (letter, neighbour)
                for letter, neighbour in self._free_neighbours(cell)
                if value & self.DIRECTIONS[letter][2]
            ]
            rng.shuffle(candidates)
            candidates.sort(key=lambda c: self._open_count(c[1]) != 1)
            for letter, neighbour in candidates:
                self._open(cell, letter)
                if self._makes_open_area(cell, neighbour):
                    self._close(cell, letter)
                else:
                    break

    def _count_loops(self) -> int:
        """Return the number of independent cycles of the maze."""
        passages = 0
        for y in range(self.height):
            for x in range(self.width):
                value = self._walls[y][x]
                if (x, y) in self.pattern_cells:
                    continue
                if not value & self.EAST and x + 1 < self.width:
                    passages += 1
                if not value & self.SOUTH and y + 1 < self.height:
                    passages += 1
        cells = self.width * self.height - len(self.pattern_cells)
        return passages - cells + 1

    def _ensure_loops(self, rng: random.Random, minimum: int) -> None:
        """Open extra walls until the maze has enough independent loops."""
        loops = self._count_loops()
        walls: list[tuple[Cell, str]] = []
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.pattern_cells:
                    continue
                for letter in ("E", "S"):
                    neighbour = self._step((x, y), letter)
                    if (neighbour is not None
                            and neighbour not in self.pattern_cells
                            and self._walls[y][x]
                            & self.DIRECTIONS[letter][2]):
                        walls.append(((x, y), letter))
        rng.shuffle(walls)
        for cell, letter in walls:
            if loops >= minimum:
                return
            neighbour = self._step(cell, letter)
            if neighbour is None:
                continue
            self._open(cell, letter)
            if self._makes_open_area(cell, neighbour):
                self._close(cell, letter)
            else:
                loops += 1

    def _solve(self) -> list[str]:
        """Find the shortest path from entry to exit (BFS)."""
        previous: dict[Cell, tuple[Cell, str]] = {}
        seen: set[Cell] = {self.entry}
        queue: deque[Cell] = deque([self.entry])
        while queue:
            cell = queue.popleft()
            if cell == self.exit_point:
                break
            value = self._walls[cell[1]][cell[0]]
            for letter, (dx, dy, bit, _) in self.DIRECTIONS.items():
                if value & bit:
                    continue
                neighbour = (cell[0] + dx, cell[1] + dy)
                if neighbour in seen:
                    continue
                seen.add(neighbour)
                previous[neighbour] = (cell, letter)
                queue.append(neighbour)
        if self.exit_point not in previous:
            raise ValueError("no path between entry and exit")
        path: list[str] = []
        cell = self.exit_point
        while cell != self.entry:
            cell, letter = previous[cell]
            path.append(letter)
        path.reverse()
        return path
