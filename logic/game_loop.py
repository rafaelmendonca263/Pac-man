from .maze_builder import Maze
from .entities import Blinky, Pinky, Inky, Clyde, Ghost
from parser import Config

from .event_handler import EventHandler
from .maze_builder import Maze

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8


def _cell_walls(maze_matrix: Any, col: int, row: int) -> int:
    if row < 0 or row >= len(maze_matrix) or col < 0 or col >= len(maze_matrix[row]):
        return 15
    cell = maze_matrix[row][col]
    if isinstance(cell, (int, float)):
        return int(cell)
    return int(getattr(cell, "walls", 0))


def _is_cell_blocked(cell: Any) -> bool:
    if isinstance(cell, (int, float)):
        return int(cell) == 15
    return int(getattr(cell, "walls", 0)) == 15


def _can_move_step(
    maze_matrix: Any,
    px: float,
    py: float,
    dx: float,
    dy: float,
    tile_size: int,
    padding: float = 6.0,
) -> bool:
    next_x = px + dx
    next_y = py + dy

    if next_x < 0 or next_y < 0:
        return False
    rows = len(maze_matrix)
    cols = len(maze_matrix[0]) if rows > 0 else 0
    if next_x + tile_size > cols * tile_size or next_y + tile_size > rows * tile_size:
        return False

    cx = int((px + tile_size * 0.5) // tile_size)
    cy = int((py + tile_size * 0.5) // tile_size)
    cur_walls = _cell_walls(maze_matrix, cx, cy)

    cell_left = cx * tile_size
    cell_right = cell_left + tile_size
    cell_top = cy * tile_size
    cell_bottom = cell_top + tile_size

    if dy < 0:
        neighbor_walls = _cell_walls(maze_matrix, cx, cy - 1)
        if (cur_walls & NORTH) or (neighbor_walls & SOUTH):
            if next_y + padding < cell_top:
                return False

    if dy > 0:
        neighbor_walls = _cell_walls(maze_matrix, cx, cy + 1)
        if (cur_walls & SOUTH) or (neighbor_walls & NORTH):
            if next_y + tile_size - padding > cell_bottom:
                return False

    if dx < 0:
        neighbor_walls = _cell_walls(maze_matrix, cx - 1, cy)
        if (cur_walls & WEST) or (neighbor_walls & EAST):
            if next_x + padding < cell_left:
                return False

    if dx > 0:
        neighbor_walls = _cell_walls(maze_matrix, cx + 1, cy)
        if (cur_walls & EAST) or (neighbor_walls & WEST):
            if next_x + tile_size - padding > cell_right:
                return False

    sample_x = next_x + (
        tile_size - padding if dx > 0 else padding if dx < 0 else tile_size * 0.5
    )
    sample_y = next_y + (
        tile_size - padding if dy > 0 else padding if dy < 0 else tile_size * 0.5
    )
    target_col = int(sample_x // tile_size)
    target_row = int(sample_y // tile_size)
    if _cell_walls(maze_matrix, target_col, target_row) == 15:
        return False

    return True


def _align_to_lane(coord: float, tile_size: int, snap_tolerance: float = 5.0) -> float:
    lane = round(coord / tile_size) * tile_size
    if abs(coord - lane) <= snap_tolerance:
        return float(lane)
    return coord


def _rects_collide(
    ax: float, ay: float, bx: float, by: float, tile_size: int, inset: int = 8
) -> bool:
    rect_a = pygame.Rect(
        int(ax) + inset // 2,
        int(ay) + inset // 2,
        max(4, tile_size - inset),
        max(4, tile_size - inset),
    )
    rect_b = pygame.Rect(
        int(bx) + inset // 2,
        int(by) + inset // 2,
        max(4, tile_size - inset),
        max(4, tile_size - inset),
    )
    return rect_a.colliderect(rect_b)


def _find_spawn_pixel(maze_matrix: Any, tile_size: int) -> tuple[float, float]:
    for row_idx, row in enumerate(maze_matrix):
        for col_idx, cell in enumerate(row):
            if not _is_cell_blocked(cell):
                return float(col_idx * tile_size), float(row_idx * tile_size)
    return float(tile_size), float(tile_size)


def _build_initial_items(
    maze_matrix: Any,
    tile_size: int,
    spawn_x: float,
    spawn_y: float,
) -> list[tuple[str, int, int]]:
    spawn_col = int(spawn_x // tile_size)
    spawn_row = int(spawn_y // tile_size)
    items: list[tuple[str, int, int]] = []

    for row_idx, row in enumerate(maze_matrix):
        for col_idx, cell in enumerate(row):
            if not _is_cell_blocked(cell) and not (
                row_idx == spawn_row and col_idx == spawn_col
            ):
                px = col_idx * tile_size
                py = row_idx * tile_size
                items.append(("dot", px, py))
    return items


class Level:
    def __init__(
        self,
        maze: Maze,
        lv_num: int,
        manager: "LevelManager",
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
    def __init__(self, config: Config) -> None:
        self._config: Config = config
        self._lives: int = config.lives
        self._points: int = 0
        self._levels: list[Level] = self._create_levels(config.levels)

    @property
    def config(self) -> Config:
        return self._config

    @property
    def player_lives(self) -> int:
        return self._lives

    @property
    def player_points(self) -> int:
        return self._points

    @property
    def levels(self) -> list[Level]:
        return self._levels

    def add_points(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("Amount of points to add must not be negative")

        self._points += amount

    def lose_life(self) -> int:
        self._lives = max(0, self._lives - 1)
        return self._lives

    def reset_run_stats(self) -> None:
        self._lives = self._config.lives
        self._points = 0

    def _create_levels(self, levels: list[tuple[int, int]]) -> list[Level]:
        output: list[Level] = []
        for lv_num, dimensions in enumerate(levels):
            maze: Maze = Maze(dimensions)
            output.append(Level(maze, lv_num, self))

        return output

    def start_level_loop(
        self,
        surface: pygame.Surface,
        renderer: Any,
        hud: Any,
        event_handler: EventHandler,
        fps: int = 60,
    ) -> str:
        """Executa os níveis em sequência: avança na vitória, repete no 'R' e para no game over."""
        last_result = "victory"

        for level in self._levels:
            level_cols = len(level.maze.grid[0]) if level.maze.grid else 0
            level_rows = len(level.maze.grid) if level.maze.grid else 0
            if level_cols and level_rows and hasattr(renderer, "tile_size"):
                hud_h = getattr(hud, "height", 58)
                surface = adapt_window_to_level(
                    cols=level_cols,
                    rows=level_rows,
                    tile_size=renderer.tile_size,
                    hud_height=hud_h,
                    current_surface=surface,
                )
                if hasattr(renderer, "sync_maze_centering"):
                    renderer.sync_maze_centering(
                        level.maze.grid, surface=surface, include_hud=True
                    )

            while True:
                result = level.run(
                    surface=surface,
                    renderer=renderer,
                    hud=hud,
                    event_handler=event_handler,
                    fps=fps,
                )
                last_result = result

                if result == "restart":
                    if self._lives <= 0:
                        self.reset_run_stats()
                    continue
                break

            if last_result == "victory":
                continue
            if last_result in ("game_over", "quit"):
                break

        return last_result
