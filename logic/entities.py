from typing import TYPE_CHECKING
from enum import Enum
from abc import ABC, abstractmethod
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
        self._facing: str = 'right'

    @property
    def facing(self) -> str:
        return self._facing
    
    @facing.setter
    def facing(self, direction: str) -> None:
        if direction not in ['up', 'down', 'left', 'right']:
            raise ValueError(f'"{direction}" is not a valid direction')
        self._facing = direction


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
            color: str,
            pacman: Player
        ) -> None:
            super().__init__(maze, position, color)
            self._target_tile: tuple[int, int]
            self._last_tile: tuple[int, int] = [-1, -1]
            self._mode: 'Ghost.Modes' = Ghost.Modes.SCATTER
            self._corner: tuple[int, int]
            self._pacman: Player = pacman

    def mode_setter(self, mode: 'Ghost.Modes') -> None:
        if not isinstance(mode, Ghost.Modes):
            raise ValueError('Mode should be a Ghost.Modes enumeration value')
        self._mode = mode

    mode = property(fset=mode_setter)

    @property
    def speed(self) -> float:
        match self._mode:
            case Ghost.Modes.SCATTER | Ghost.Modes.CHASE:
                return GHOST_SPEED
            case Ghost.Modes.FRIGHTENED:
                return FRIGHTNED_SPEED
            case Ghost.Modes.EATEN:
                return EATEN_SPEED

    def move(self) -> bool:
        temp: tuple[int, int] = self.position
        direction: str = self._get_best_direction()
        if super().move(direction):
            print(self._target_tile)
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
        x, y = self.position
        current_cell: 'Maze.Cell' = self._maze.grid[x][y]

        return min(
            (pair for pair in current_cell.open_neighbours
            if pair[0].pos != self._last_tile),
            key=lambda cell: sqrt(
                abs(cell[0].pos[0] - self._target_tile[0]) ** 2 +
                abs(cell[0].pos[1] - self._target_tile[1])) ** 2
        )[1]

    @abstractmethod
    def _set_chase_target_tile(self) -> None:
        pass

    @property
    def _target_tile(self) -> tuple[int, int]:
        match self._mode:
            case Ghost.Modes.SCATTER | Ghost.Modes.EATEN:
                return self._corner
            case Ghost.Modes.FRIGHTENED:
                # to do: frightened pathfinding
                ...
            case Ghost.Modes.CHASE:
                return self._set_chase_target_tile()


class Blinky(Ghost):
    def __init__(self, maze: 'Maze', pacman: Player):
        super().__init__(maze, (maze.size[0] - 1, 0), Fore.RED, pacman)
        self._corner: tuple[int, int] = (maze.size[0] + 1, -2)

    def _set_chase_target_tile(self) -> tuple[int, int]:
        x: int = self._pacman.position[0]
        y: int = self._pacman.position[1]

        return (x, y)


class Pinky(Ghost):
    def __init__(self, maze: 'Maze', pacman: Player):
        super().__init__(maze, (0, 0), Fore.LIGHTMAGENTA_EX, pacman)
        self._corner: tuple[int, int] = (-2, -2)

    def _set_chase_target_tile(self) -> tuple[int, int]:
        x: int = self._pacman.position[1]
        y: int = self._pacman.position[0]

        return (x, y)
        #match self._pacman.facing:
        #    case 'up':
        #        return (x, y)
        #    case 'down':
        #        pass
        #    case 'left':
        #        pass
        #    case 'right':
        #        pass


class Inky(Ghost):
    def __init__(self, maze: 'Maze', pacman: Player):
        super().__init__(maze, [c - 1 for c in maze.size], Fore.CYAN, pacman)
        self._corner: tuple[int, int] = tuple([c + 1 for c in maze.size])

    def _set_chase_target_tile(self) -> tuple[int, int]:
        x: int = self._pacman.position[0]
        y: int = self._pacman.position[1]

        return (x, y)


class Clyde(Ghost):
    def __init__(self, maze: 'Maze', pacman: Player):
        super().__init__(maze, (0, maze.size[1] - 1), Fore.GREEN, pacman)
        self._corner: tuple[int, int] = (-2, maze.size[1] + 1)

    def _set_chase_target_tile(self) -> tuple[int, int]:
        x: int = self._pacman.position[0]
        y: int = self._pacman.position[1]

        return (x, y)
