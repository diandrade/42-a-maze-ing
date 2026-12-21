"""mazegen: a small, reusable maze generator.

Example:
    >>> from mazegen import MazeGenerator
    >>> maze = MazeGenerator(20, 15, entry=(0, 0), exit_point=(19, 14),
    ...                      perfect=True, seed=42)
    >>> maze.generate()
    >>> len(maze.walls), len(maze.walls[0])
    (15, 20)
    >>> "".join(maze.solution)  # doctest: +SKIP
    'ESSE...'
"""

from .generator import MazeGenerator

__all__ = ["MazeGenerator"]
