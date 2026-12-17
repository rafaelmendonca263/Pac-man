from abc import ABC
from typing import TYPE_CHECKING

from .max_values import MAX_SPEED

if TYPE_CHECKING:
    from .maze_builder import Maze


class Entity(ABC):
    def __init__(
        self,
        maze: "Maze",
        position: tuple[int, int],
        speed: float = 2,
    ) -> None:
        self._maze: "Maze" = maze
        self._pos: list[int] = list(position)
        self._speed: float = speed

    @property
    def position(self) -> tuple[int, int]:
        return (self._pos[0], self._pos[1])

    @property
    def speed(self) -> float:
        return self._speed

    @speed.setter
    def speed(self, value: float) -> None:
        if not 0 < value < MAX_SPEED:
            raise ValueError(f"Entity speed must be > 0 and < {MAX_SPEED}")

        self._speed = value

    def move(self, direction: str) -> bool:
        try:
            match direction:
                case "up":
                    self._move_up()
                case "right":
                    self._move_right()
                case "down":
                    self._move_down()
                case "left":
                    self._move_left()
        except Exception:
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
    pass


class Ghost(Entity):
    pass
