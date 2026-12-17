from mazegenerator import MazeGenerator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .entities import Entity


class Maze:
    """A maze made of cells, generated with a MazeGenerator.

    The maze is stored as a 2D grid of `Maze.Cell` objects. Each cell
    holds a bitmask describing which of its walls are present, along
    with information about collectibles placed on it.

    Attributes:
        generator: The MazeGenerator instance used to produce the maze.
        grid: A 2D list of cells, indexed as `grid[y][x]`.
    """

    class Cell:
        """A single cell of the maze.

        Attributes:
            walls: Bitmask describing which walls surround the cell. A
                value of 15 means all four walls are present, which
                marks the cell as part of a pattern.
            pos: The (x, y) coordinates of the cell in the grid.
            has_pacgum: Whether the cell contains a pac-gum.
            has_super_pacgum: Whether the cell contains a super pac-gum.
        """

        def __init__(
                self,
                maze_grid: list[list['Maze.Cell']],
                walls: int,
                pos: tuple[int, int],
                has_pacgum: bool = False,
                has_super_pacgum: bool = False
            ):
            """Initializes a Cell.

            Args:
                walls: Bitmask describing which walls surround the cell.
                pos: The (x, y) coordinates of the cell in the grid.
                has_pacgum: Whether the cell contains a pac-gum.
                    Defaults to False.
                has_super_pacgum: Whether the cell contains a super
                    pac-gum. Defaults to False.
            """
            self.grid: list[list['Maze.Cell']] = maze_grid
            self.walls: int = walls
            self.pos: tuple[int, int] = pos
            self.has_pacgum: bool = has_pacgum
            self.has_super_pacgum: bool = has_super_pacgum
            self.occupators: list['Entity'] = []

        @property
        def closed_walls(self) -> list[str]:
            directions = ['up', 'right', 'down', 'left']

            return [
                direction
                for bit, direction in enumerate(directions)
                if self.walls & (1 << bit)
            ]

        @property
        def open_neighbours(self) -> list[tuple['Maze.Cell', str]]:
            x, y = self.pos
            directions: dict[str, tuple[int, int]] = {
                'up': (0,-1),
                'right': (1,0),
                'down': (0,1),
                'left': (-1,0)
            }

            return [(self.grid[y+dy][x+dx], d)
                    for d, (dx, dy) in directions.items()
                    if d not in self.closed_walls]

        @property
        def is_pattern(self) -> bool:
            """bool: Whether the cell is part of the pattern.

            A cell is considered part of the pattern when all four of
            its walls are closed (`walls == 15`).
            """
            return self.walls == 15

    def __init__(
            self,
            size: tuple[int, int]
        ) -> None:
        """Initializes the Maze and generates its grid.

        Args:
            size: The (width, height) of the maze in cells.
        """
        self.generator: MazeGenerator = MazeGenerator(
            size,
            False,
            (0, 0),
            (0, 0)
        )

        self.size: tuple[int, int] = size
        self.grid = self._build_maze()

    def _build_maze(self) -> list[list['Maze.Cell']]:
        """Generates the maze and converts it into a grid of cells.

        Runs the underlying generator, then wraps each raw wall value
        in a `Maze.Cell` along with its (x, y) position.

        Returns:
            A 2D list of `Maze.Cell` objects, indexed as `grid[y][x]`.
        """
        maze: list[list['Maze.Cell']] = []

        self.generator.generate()
        for y, row in enumerate(self.generator.maze):
            maze.append([])
            for x, cell in enumerate(row):
                maze[y].append(Maze.Cell(maze, cell, (x, y)))

        return maze
