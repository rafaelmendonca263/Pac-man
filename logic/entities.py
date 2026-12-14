from .max_values import MAX_SPEED
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod
from math import sqrt

if TYPE_CHECKING:
    from .maze_builder import Maze

class Entity:
    def __init__(
        self,
        maze: 'Maze',
        position: tuple[int, int],
        speed: float
    ) -> None:
        self._maze: 'Maze' = maze
        self._starting_pos = position
        self._pos: list[int, int] = list(self._starting_pos)
        self._speed: float = speed

    @property
    def position(self) -> tuple[int, int]:
        return self._pos

    @property
    def speed(self) -> float:
        return self._speed

    @speed.setter
    def speed(self, value: float) -> None:
        if not 0 < value < MAX_SPEED:
            raise ValueError(f'Entity speed must be > 0 and < {MAX_SPEED}')

        self._speed = value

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
        self._pos[0] -= 1

    def _move_right(self) -> None:
        self._pos[1] += 1

    def _move_down(self) -> None:
        self._pos[0] += 1

    def _move_left(self) -> None:
        self._pos[1] -= 1


class Player(Entity):
    def __init__(
        self,
        maze: Maze,
        position: tuple[int, int],
    ) -> None:
        super().__init__(maze, position, 2)


class Ghost(ABC, Entity):
    def __init__(
            self,
            maze: Maze,
            position: tuple[int, int],
        ) -> None:
            super().__init__(maze, position, 3)
            self._target_tile: tuple[int, int]
            self._last_tile: tuple[int, int] = [-1, -1]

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
        current_cell: Maze.Cell = self._maze.grid[x][y]

        return min(
            (pair for pair in current_cell.open_neighbours
            if pair[0].pos != self._last_tile),
            key=lambda cell: abs(cell[0].pos[0] - self._target_tile[0]) +
                            abs(cell[0].pos[1] - self._target_tile[1])
        )[0]

    @abstractmethod
    def _set_target_tile(self, mode: str) -> None:
        pass


class Blinky(Ghost):
    def __init__(self, maze):
        super().__init__(maze, (self._maze.size[0], 0))


class Pinky(Ghost):
    def __init__(self, maze):
        super().__init__(maze, (0, 0))


class Inky(Ghost):
    def __init__(self, maze):
        super().__init__(maze, self._maze.size)


class Clyde(Ghost):
    def __init__(self, maze):
        super().__init__(maze, (0, self._maze.size[1]))
