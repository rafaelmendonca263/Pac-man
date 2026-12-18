from enum import Enum
from logic import Maze


class Walls(Enum):
    """Represents the possible states to print a wall.

    Attributes:
        EMPTY: No top wall.
        TOP: Top wall.
        LEFT: Left wall only.
        RIGHT: Right wall only.
        LEFT_AND_RIGHT: Left and right wall in the same cell.
    """
    EMPTY = '     '

    TOP = '█████'

    RIGHT = '    █'

    LEFT = '█    '

    LEFT_AND_RIGHT = '█   █'

    def __str__(self) -> str:
        """Turns each value into a string

        Converts each value into a string for them to be printable instead of
        an instance.

        Returns:
            str: The value being retrieved as a string.
        """
        return str(self.value)

class Display:
    @staticmethod
    def _get_closed_walls(cell) -> list[str]:
        directions = ["North", "East", "South", "West"]

        return [
            direction
            for i, direction in enumerate(directions)
            if cell & (1 << i)
        ]

    @classmethod
    def _get_combo(cls, walls) -> str:
        if 'East' in walls and 'West' in walls:
            combo = Walls.LEFT_AND_RIGHT
        elif 'East' in walls:
            combo = Walls.RIGHT
        elif 'West' in walls:
            combo = Walls.LEFT
        else:
            combo = Walls.EMPTY

        return str(combo)

    @classmethod
    def print_maze(cls, maze: Maze) -> str:
        """Returns the main maze output string for the user.

        Goes through the whole maze to append each cell's walls to the output
        string.
        It does this by going through each row tiwce, one to append the top
        wall of each cell, and another one to append both side's walls. After
        going through the entire maze, it appends a full line on the bottom to
        serve as the bottom wall for the bottom-most cells.
        This way of printing works because wach cell shares walls, so printing
        only the top wall of each cell hence printing the bottom wall too.

        Args:
            maze (Maze): class Maze containing all its attributes.
            maze.width (int): Maze width.j
            solution (list[Maze.Cell]): Cells that form the solution path.
            g_color (str): the color the grid will be displayed.
            logo_color (str): the color the logo will be displayed.
            entry_color (str): the color the entry will be displayed.
            exit_color (str): the color the exit will be displayed.
            path_color (str): the color the path will be displayed.

        Returns:
            output: str
        """

        output: str = ''

        for row in maze.grid:
            for i in range(2):
                place_in_row: int = 0

                output += '██'
                for cell in row:
                    walls = cls._get_closed_walls(cell.walls)
                    if i == 0:
                        if 'North' in walls:
                            output += str(Walls.TOP)
                        else:
                            output += str(Walls.LEFT_AND_RIGHT)
                    else:
                        if len(walls) == 4:
                            output += cls._get_combo(cls._get_closed_walls(15))
                        else:
                            output += cls._get_combo(walls)

                    if place_in_row == maze.size[1] - 1:
                        output += '██\n'

                    place_in_row += 1

        output += '██'
        for _ in range(maze.size[1]):
            output += '█████'
        output += '██'

        return output
