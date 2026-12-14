from .maze_builder import Maze
from .entities import Blinky, Pinky, Inky, Clyde, Ghost
from parser import Config


class Level:
    def __init__(
        self,
        maze: Maze,
        lv_num: int,
        manager: 'LevelManager'
    ) -> None:
        self._map: Maze = maze
        self._number: int = lv_num
        self._manager: LevelManager = manager
        self._ghosts: list[Ghost] = [
            Blinky(maze),
            Pinky(maze),
            Inky(maze),
            Clyde(maze)
        ]

    def _init_level(self) -> None:
        pass

    def run(self) -> None:
        self._init_level()
        # To do: build level loop
        pass


class LevelManager:
    def __init__(self, config: Config):
        self._config: Config = config
        self._lives: int = config.lives
        self._points: int = 0
        self._levels: list[Maze] = self._create_levels(config.levels)

    @property
    def player_lives(self) -> int:
        return self._lives

    @property
    def player_points(self) -> int:
        return self._points

    def add_points(self, amount: int) -> None:
        if amount < 0:
            raise ValueError('Amount of points to add must not be negative')

        self._points += amount

    def _create_levels(self, levels: list[tuple[int, int]]) -> list[Level]:
        output: list[Level] = []
        for lv_num, dimentions in enumerate(levels):
            map: Maze = Maze(dimentions)

            output.append(Level(map, lv_num, self))

        return output

    def start_level_loop(self) -> None:
        """Starts the levels loop"""

        for level in self._levels:
            level.run()
