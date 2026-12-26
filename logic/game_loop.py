from .maze_builder import Maze
from .entities import Blinky, Pinky, Inky, Clyde, Ghost, Player
from parser import Config
from graphics import Display
import time
import readchar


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
        self._player: Player = Player(maze, (3, 3))
        self._ghosts: list[Ghost] = [
            Blinky(maze, self._player),
            Pinky(maze, self._player),
            Inky(maze, self._player),
            Clyde(maze, self._player)
        ]
        self._mode: Ghost.Modes = Ghost.Modes.SCATTER
        self._mode_start: float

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

    def _update_ghosts_mode(self) -> None:
        for ghost in self._ghosts:
            ghost.mode = self._mode

    def _tick_update(self) -> None:
        mode_time: float = time.time() - self._mode_start

        if mode_time >= 20 and self._mode == Ghost.Modes.CHASE:
            self._mode = Ghost.Modes.SCATTER
            mode_time = time.time()
        if mode_time >= 7 and self._mode == Ghost.Modes.SCATTER:
            self._mode = Ghost.Modes.CHASE
            mode_time = time.time()

        self._update_ghosts_mode()
        print(str(self._mode) + '\n')

        for ghost in self._ghosts:
            print(ghost.__class__.__name__ + ':')
            ghost.move()

    def run(self) -> None:
        self._mode_start = time.time()

        while True:
            #EventHandler.handle_global_events()

            print(Display.print_maze(self._map))
            self._player.move(self._get_movement())
            self._tick_update()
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
