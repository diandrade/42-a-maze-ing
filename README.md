*This project has been created as part of the 42 curriculum by <login1>[, <login2>].*

# A-Maze-ing

## Description

A-Maze-ing reads a configuration file, generates a maze, writes it to a file
using a hexadecimal wall encoding and displays it in the terminal with an
interactive menu. The generation logic lives in a standalone, pip-installable
package called `mazegen`.

Two modes are supported:

- `PERFECT=True`: a perfect maze (a spanning tree), with exactly one path
  between any two cells.
- `PERFECT=False` (default): a board usable by a Pac-Man-like game. Every
  corridor is reachable, the four corners and the centre are open, there are
  at least two independent loops, and dead-ends are removed whenever the
  geometry allows it.

In both modes the maze is coherent (shared walls match), has closed external
borders, never contains a 3x3 open area and draws a "42" with fully closed
cells (omitted, with an error message, when the maze is smaller than 9x7).

## Instructions

```bash
make install      # flake8, mypy and build
make run          # python3 a_maze_ing.py config.txt
make debug        # runs the program under pdb
make lint         # flake8 + mypy
make lint-strict  # flake8 + mypy --strict
make build        # builds the mazegen package and copies the .whl to the root
make clean        # removes caches and build artifacts
```

Direct usage: `python3 a_maze_ing.py config.txt`.

Interactive menu: 1 re-generate, 2 show/hide the shortest path, 3 rotate wall
colours, 4 quit, 5 switch algorithm, 6 rotate the "42" colour.

Install the reusable package: `pip install mazegen-1.0.0-py3-none-any.whl`.

## Configuration file

One `KEY=VALUE` pair per line. Lines starting with `#` and empty lines are
ignored.

| Key | Required | Description | Example |
|---|---|---|---|
| `WIDTH` | yes | Number of columns (> 0) | `WIDTH=20` |
| `HEIGHT` | yes | Number of rows (> 0) | `HEIGHT=15` |
| `ENTRY` | yes | Entry cell `x,y` | `ENTRY=0,0` |
| `EXIT` | yes | Exit cell `x,y` (different from entry) | `EXIT=19,14` |
| `OUTPUT_FILE` | yes | Output file name | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | yes | `True` or `False` | `PERFECT=True` |
| `SEED` | no | Integer seed for reproducible mazes | `SEED=42` |
| `ALGORITHM` | no | `dfs` (default) or `prim` | `ALGORITHM=prim` |

Entry and exit must be inside the maze and outside the "42" pattern. Any
invalid configuration prints a clear error message and exits with status 1.

## Output file

One hexadecimal digit per cell, row by row (bit 0 = North, 1 = East,
2 = South, 3 = West; a set bit is a closed wall). Then an empty line, the
entry coordinates, the exit coordinates and the shortest path using
`N`, `E`, `S`, `W`. Every line ends with `\n`.

## Algorithms

- **Recursive backtracker (DFS)**, the default: iterative depth-first search
  with random neighbour choice. It is simple, fast, always yields a spanning
  tree and produces long winding corridors, which look like a classic maze.
- **Randomized Prim** (bonus): grows the tree from a random frontier edge,
  producing shorter, branchier corridors.

For `PERFECT=False`, the spanning tree is "braided": every dead-end is
connected to a neighbouring cell (preferably another dead-end) unless this
would create a 3x3 open area. If fewer than two loops remain, extra walls are
opened (with the same 3x3 restriction). The shortest path is found with a
breadth-first search.

Why: a spanning tree is exactly a perfect maze, and braiding it is the
simplest way to obtain a connected board with loops and no dead-ends.

## Reusable module (`mazegen`)

The class `MazeGenerator` (`mazegen/generator.py`) is independent from the
configuration parser, the menu and the display.

```python
from mazegen import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit_point=(19, 14),
    perfect=True,
    seed=42,
    algorithm="dfs",
)
maze.generate()

maze.walls           # list[list[int]]: walls[y][x], bit set = closed wall
maze.solution        # shortest path, e.g. ["E", "S", "S", ...]
maze.path_cells()    # the same path as a list of (x, y) cells
maze.pattern_cells   # cells of the "42" pattern
maze.pattern_error   # message when the pattern was omitted, else None
maze.to_hex_rows()   # hexadecimal rows
maze.to_output()     # full content of the output file
```

Custom parameters: `width`, `height`, `entry`, `exit_point`, `perfect`,
`seed` (same seed, same maze) and `algorithm` (`"dfs"` or `"prim"`). Invalid
parameters raise `ValueError`. Change `maze.seed` and call `generate()` again
to build a new maze with the same object.

Build the package from the sources: `make install && make build`.

## Team and project management

- Roles: <to fill in: who did what>
- Planning: <anticipated planning and how it evolved>
- What worked well / what could be improved: <to fill in>
- Tools: Git, flake8, mypy, python-build, Claude (AI assistant)

## Advanced features

Two generation algorithms (`dfs`, `prim`) selectable in the config and from
the menu, and a fully braided default mode with no fixable dead-end.

## Resources

- Jamis Buck, *Mazes for Programmers* and the "Maze Generation" blog series.
- Wikipedia: Maze generation algorithm, Spanning tree.
- Python docs: `random`, `collections.deque`, `dataclasses`.
- Python Packaging User Guide: https://packaging.python.org

AI usage: Claude (Anthropic) was used to generate the initial version of the
code, the Makefile and this README, and to write automated checks of the
generated mazes (wall coherence, connectivity, perfection, loops, 3x3 areas).
Every part must be reviewed and understood by the team before submission.
