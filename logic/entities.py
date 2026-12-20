from typing import TYPE_CHECKING
from abc import ABC, abstractmethod
from enum import Enum
from math import sqrt
from colorama import Fore
from .const_values import (
    EATEN_SPEED,
    GHOST_SPEED,
    FRIGHTNED_SPEED,
    PACMAN_SPEED
)

if TYPE_CHECKING:
    from .maze_builder import Maze


class Entity:
    def __init__(
        self,
        maze: 'Maze',
        position: tuple[int, int],
        color: str
    ) -> None:
        self._maze: 'Maze' = maze
        self._starting_pos = position
        self._pos: list[int, int] = list(self._starting_pos)
        self._speed: float
        self._color: str = color
        self._cell.occupators.append(self)

    @property
    def position(self) -> tuple[int, int]:
        return self._pos

    @property
    def _cell(self) -> 'Maze.Cell':
        return self._maze.grid[self._pos[0]][self._pos[1]]

    @property
    def speed(self) -> float:
        return self._speed

    @property
    def color(self) -> str:
        return self._color

    def move(self, direction: str) -> bool:
        try:
            match direction:
                case 'up':
                    self._move_up()
                case 'right':
                    self._move_right()
                case 'down':
                    self._move_down()
                case 'left':
                    self._move_left()
        except:
            return False

        return True

    def _move_up(self) -> None:
        if 'up' in self._cell.closed_walls:
            raise RuntimeError('cannot move up')
        self._cell.occupators.remove(self)
        self._pos[0] -= 1
        self._cell.occupators.append(self)

    def _move_right(self) -> None:
        if 'right' in self._cell.closed_walls:
            raise RuntimeError('cannot move right')
        self._cell.occupators.remove(self)
        self._pos[1] += 1
        self._cell.occupators.append(self)

    def _move_down(self) -> None:
        if 'down' in self._cell.closed_walls:
            raise RuntimeError('cannot move down')
        self._cell.occupators.remove(self)
        self._pos[0] += 1
        self._cell.occupators.append(self)

    def _move_left(self) -> None:
        if 'left' in self._cell.closed_walls:
            raise RuntimeError('cannot move left')
        self._cell.occupators.remove(self)
        self._pos[1] -= 1
        self._cell.occupators.append(self)


class Player(Entity):
    def __init__(
        self,
        maze: 'Maze',
        position: tuple[int, int],
    ) -> None:
        super().__init__(maze, position, Fore.YELLOW)
        self._speed = PACMAN_SPEED


class Ghost(ABC, Entity):
    class Modes(Enum):
        CHASE: str = 'chase'
        SCATTER: str = 'scatter'
        FRIGHTENED: str = 'frightened'
        EATEN: str = 'eaten'

    def __init__(
            self,
            maze: 'Maze',
            position: tuple[int, int],
            color: str
        ) -> None:
            super().__init__(maze, position, color)
            self._target_tile: tuple[int, int]
            self._last_tile: tuple[int, int] = [-1, -1]
            self._mode: Ghost.Modes = Ghost.Modes.SCATTER

    @property
    def speed(self) -> float:
        match self._mode:
            case Ghost.Modes.SCATTER | Ghost.Modes.CHASE:
                return GHOST_SPEED
            case Ghost.Modes.FRIGHTENED:
                return FRIGHTNED_SPEED
            case Ghost.Modes.EATEN:
                return EATEN_SPEED

    def move(self, direction) -> bool:
        temp: tuple[int, int] = self.position
        if super().move(direction):
            self._last_tile = temp
            return True
        return False

    def _get_pacman_pos(self) -> tuple[int, int]:
        return next(
            (cell.pos for row in self._maze.grid for cell in row
            if any(isinstance(e, Player) for e in cell.occupators)),
            None
        )

    def _get_best_direction(self) -> str:
        # to do: exclude last cell from available cells
        x, y = self.position
        current_cell: 'Maze.Cell' = self._maze.grid[x][y]

        return min(
            (pair for pair in current_cell.open_neighbours
            if pair[0].pos != self._last_tile),
            key=lambda cell: sqrt(
                abs(cell[0].pos[0] - self._target_tile[0]) ** 2 +
                abs(cell[0].pos[1] - self._target_tile[1])) ** 2
        )[0]

    @abstractmethod
    def _set_target_tile(self, mode: str) -> None:
        pass


class Blinky(Ghost):
    def __init__(self, maze: 'Maze'):
        super().__init__(maze, (maze.size[0] - 1, 0), Fore.RED)

    def _set_target_tile(self, mode: str) -> None:
        pass


class Pinky(Ghost):
    def __init__(self, maze: 'Maze'):
        super().__init__(maze, (0, 0), Fore.LIGHTMAGENTA_EX)

    def _set_target_tile(self, mode: str) -> None:
        pass


class Inky(Ghost):
    def __init__(self, maze: 'Maze'):
        super().__init__(maze, [c - 1 for c in maze.size], Fore.CYAN)

    def _set_target_tile(self, mode: str) -> None:
        pass


class Clyde(Ghost):
    def __init__(self, maze: 'Maze'):
        super().__init__(maze, (0, maze.size[1] - 1), Fore.LIGHTRED_EX)

    def _set_target_tile(self, mode: str) -> None:
        pass
