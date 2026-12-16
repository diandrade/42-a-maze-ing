import random

NORTH, EAST, SOUTH, WEST = 1, 2, 4, 8
ALL_WALLS = NORTH | EAST | SOUTH | WEST

MOVES = {
    NORTH: (0, -1, SOUTH),
    EAST: (1, 0, WEST),
    SOUTH: (0, 1, NORTH),
    WEST: (-1, 0, EAST),
}


class MazeGenerator:
    def __init__(
        self, width: int, height: int, seed: int | None = None
    ) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be positive")
        self.width = width
        self.height = height
        self.seed = random.randrange(2**32) if seed is None else seed
        self.grid = self._closed_grid()

    def _closed_grid(self) -> list[list[int]]:
        return [[ALL_WALLS] * self.width for _ in range(self.height)]

    def neighbours(self, x: int, y: int) -> list[tuple[int, int, int]]:
        result = []
        for direction, (dx, dy, _) in MOVES.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height:
                result.append((direction, nx, ny))
        return result

    def open_wall(self, x: int, y: int, direction: int) -> None:
        dx, dy, opposite = MOVES[direction]
        nx, ny = x + dx, y + dy
        for cx, cy in ((x, y), (nx, ny)):
            if not (0 <= cx < self.width and 0 <= cy < self.height):
                raise ValueError("cannot open a wall outside the maze")
        self.grid[y][x] &= ~direction
        self.grid[ny][nx] &= ~opposite

    def generate(self) -> list[list[int]]:
        rng = random.Random(self.seed)
        self.grid = self._closed_grid()
        visited = {(0, 0)}
        stack = [(0, 0)]
        while stack:
            x, y = stack[-1]
            options = [
                (direction, nx, ny)
                for direction, nx, ny in self.neighbours(x, y)
                if (nx, ny) not in visited
            ]
            if not options:
                stack.pop()
                continue
            direction, nx, ny = rng.choice(options)
            self.open_wall(x, y, direction)
            visited.add((nx, ny))
            stack.append((nx, ny))
        return self.grid
