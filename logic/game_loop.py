from .maze_builder import Maze
from .entities import Blinky, Pinky, Inky, Clyde, Ghost, Player
from parser import Config
from graphics import Display
from time import sleep
import readchar
import os
import sys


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
        self._player: Player = Player(maze, (3, 3))

    @staticmethod
    def _get_movement() -> str:
        key = readchar.readkey()
        direction: str = ''

        match key:
            case 'w' | 'W':
                direction = 'up'
            case 'a' | 'A':
                direction = 'left'
            case 's' | 'S':
                direction = 'down'
            case 'd' | 'D':
                direction = 'right'

        return direction

    def run(self) -> None:
        while True:
            #EventHandler.handle_global_events()

            self._player.move(self._get_movement())
            os.system('clear')
            print(Display.print_maze(self._map))
            #sys.exit(0)
            #sleep(.5)


class LevelManager:
    def __init__(self, config: Config):
        self._config: Config = config
        self._lives: int = config.lives
        self._points: int = 0
        self._levels: list[Level] = self._create_levels(config.levels)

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
