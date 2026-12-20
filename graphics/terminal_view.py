from colorama import Fore
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from logic import Maze

class Display:
    @classmethod
    def _get_combo(cls, cell: 'Maze.Cell') -> str:
        middle: str = '   '
        if len(cell.occupators) > 0:
            middle_color: str = cell.occupators[-1].color
            middle = middle_color + '███' + Fore.RESET


        if 'left' in cell.closed_walls and 'right' in cell.closed_walls:
            combo = '█' + middle + '█'
        elif 'left' in cell.closed_walls:
            combo = '█' + middle + ' '
        elif 'right' in cell.closed_walls:
            combo = ' ' + middle + '█'
        else:
            combo = ' ' + middle + ' '

        return str(combo)

    @classmethod
    def print_maze(cls, maze: 'Maze') -> str:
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
                    if i == 0:
                        if 'up' in cell.closed_walls:
                            output += '█████'
                        else:
                            output += '█   █'
                    else:
                        if len(cell.closed_walls) == 4:
                            output += '█   █'
                        else:
                            output += cls._get_combo(cell)

                    if place_in_row == maze.size[1] - 1:
                        output += '██\n'

                    place_in_row += 1

        output += '██'
        for _ in range(maze.size[1]):
            output += '█████'
        output += '██'

        return output
