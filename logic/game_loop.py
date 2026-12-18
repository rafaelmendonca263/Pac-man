from typing import Any

import pygame

import graphics.pygame_to_MLX as mlx
from graphics.pygame_to_MLX import adapt_window_to_level
from .maze_builder import Maze
from .entities import Blinky, Pinky, Inky, Clyde, Ghost
from parser import Config

from .event_handler import EventHandler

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


def _draw_hud(
    surface: pygame.Surface,
    renderer: Any,
    hud: Any,
    manager: "LevelManager",
    level_num: int,
    time_left: float,
) -> None:
    if hud is None or not isinstance(surface, pygame.Surface):
        return
    life_icon = (
        renderer.pacman_frames["right"][0]
        if getattr(renderer, "pacman_frames", {}).get("right")
        else None
    )
    hud.draw(
        surface=surface,
        score=manager.player_points,
        highscore=getattr(manager, "highscore", 0),
        lives=manager.player_lives,
        level_num=level_num,
        total_levels=len(manager.levels),
        time_left=time_left,
        life_icon=life_icon,
    )


def _draw_status_card(
    surface: pygame.Surface,
    title: str,
    subtitle: str,
    accent: tuple[int, int, int],
    hold_ms: int = 0,
    fps: int = 30,
) -> None:
    if surface is None or not isinstance(surface, pygame.Surface):
        return
    if not pygame.font.get_init():
        pygame.font.init()

    w, h = surface.get_size()
    dim = pygame.Surface((w, h), pygame.SRCALPHA)
    dim.fill((8, 10, 22, 185))
    surface.blit(dim, (0, 0))

    title_font = pygame.font.SysFont(None, 46)
    sub_font = pygame.font.SysFont(None, 26)
    title_surf = title_font.render(title, True, accent)
    sub_surf = sub_font.render(subtitle, True, (235, 240, 255))

    box = pygame.Rect(
        0,
        0,
        max(title_surf.get_width(), sub_surf.get_width()) + 64,
        title_surf.get_height() + sub_surf.get_height() + 54,
    )
    box.center = (w // 2, h // 2)

    pygame.draw.rect(surface, (18, 22, 38), box, border_radius=12)
    pygame.draw.rect(surface, accent, box, width=3, border_radius=12)
    surface.blit(title_surf, title_surf.get_rect(center=(w // 2, box.top + 36)))
    surface.blit(sub_surf, sub_surf.get_rect(center=(w // 2, box.bottom - 26)))

    if hold_ms > 0:
        mlx.mlx_sync(fps)
        pygame.time.delay(hold_ms)


class Level:
    def __init__(
        self,
        maze: Maze,
        lv_num: int,
        manager: "LevelManager",
    ) -> None:
        self._maze: Maze = maze
        self._number: int = lv_num
        self._manager: LevelManager = manager

    @property
    def maze(self) -> Maze:
        return self._maze

    @property
    def number(self) -> int:
        return self._number

    @property
    def manager(self) -> "LevelManager":
        return self._manager

    def _item_points(self, item_name: str) -> int:
        cfg = self._manager.config
        if item_name == "strawberry":
            return getattr(cfg, "pp_pacgum", cfg.pacgum)
        if item_name == "apple":
            return getattr(cfg, "pp_super_pacgum", cfg.pacgum)
        return cfg.pacgum

    def run(
        self,
        surface: pygame.Surface,
        renderer: Any,
        hud: Any,
        event_handler: EventHandler,
        fps: int = 60,
    ) -> str:
        clock = pygame.time.Clock()
        tile_size: int = renderer.tile_size
        maze_matrix = self._maze.grid

        time_left: float = float(self._manager.config.lv_max_time)
        paused: bool = False
        overlay_state: str | None = None

        spawn_x, spawn_y = _find_spawn_pixel(maze_matrix, tile_size)
        pac_x: float = spawn_x
        pac_y: float = spawn_y
        pac_dir: str = "right"
        pac_frame: int = 0
        anim_timer: float = 0.0
        speed: float = float(tile_size * 5)

        items: list[tuple[str, int, int]] = _build_initial_items(
            maze_matrix, tile_size, spawn_x, spawn_y
        )
        ghosts: list[tuple[str, int, int]] = []

        while True:
            mlx_clock = getattr(mlx, "_clock", None)
            if mlx_clock is not None:
                raw_dt = mlx_clock.get_time() / 1000.0
                dt = raw_dt if raw_dt > 0 else (1.0 / max(1, fps))
            else:
                dt = clock.tick(fps) / 1000.0

            dt = min(dt, 0.05)

            events = event_handler.poll_events()
            event_handler.handle_global_events(events)

            for event in events:
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p and overlay_state in (None, "paused"):
                        paused = not paused
                        overlay_state = "paused" if paused else None
                    elif event.key == pygame.K_r and overlay_state in ("victory", "game_over"):
                        return "restart"
                    elif overlay_state == "victory" and event.key in (
                        pygame.K_RETURN,
                        pygame.K_SPACE,
                    ):
                        return "victory"

            keybinds = event_handler.handle_keybinds()

            if not paused and overlay_state is None:
                time_left = max(0.0, time_left - dt)

                desired_dir: str | None = None
                if keybinds.get("up"):
                    desired_dir = "up"
                elif keybinds.get("down"):
                    desired_dir = "down"
                elif keybinds.get("left"):
                    desired_dir = "left"
                elif keybinds.get("right"):
                    desired_dir = "right"

                step = speed * dt
                vectors = {
                    "up": (0.0, -step),
                    "down": (0.0, step),
                    "left": (-step, 0.0),
                    "right": (step, 0.0),
                }

                moved = False
                if desired_dir is not None:
                    dx, dy = vectors[desired_dir]
                    test_x = (
                        _align_to_lane(pac_x, tile_size)
                        if desired_dir in ("up", "down")
                        else pac_x
                    )
                    test_y = (
                        _align_to_lane(pac_y, tile_size)
                        if desired_dir in ("left", "right")
                        else pac_y
                    )
                    if _can_move_step(maze_matrix, test_x, test_y, dx, dy, tile_size):
                        pac_x = test_x + dx
                        pac_y = test_y + dy
                        pac_dir = desired_dir
                        moved = True

                if not moved and pac_dir in vectors:
                    dx, dy = vectors[pac_dir]
                    if _can_move_step(maze_matrix, pac_x, pac_y, dx, dy, tile_size):
                        pac_x += dx
                        pac_y += dy
                        moved = True

                if moved:
                    anim_timer += dt
                    if anim_timer >= 0.12:
                        anim_timer = 0.0
                        pac_frame = (pac_frame + 1) % 3
                else:
                    pac_frame = 0

                pac_cx = pac_x + tile_size * 0.5
                pac_cy = pac_y + tile_size * 0.5
                pickup_radius = tile_size * 0.45
                remaining_items: list[tuple[str, int, int]] = []

                for item_name, ix, iy in items:
                    item_cx = ix + tile_size * 0.5
                    item_cy = iy + tile_size * 0.5
                    dist_sq = (pac_cx - item_cx) ** 2 + (pac_cy - item_cy) ** 2
                    if dist_sq <= pickup_radius ** 2:
                        self._manager.add_points(self._item_points(item_name))
                    else:
                        remaining_items.append((item_name, ix, iy))

                items = remaining_items

                for _, gx, gy in ghosts:
                    if _rects_collide(pac_x, pac_y, gx, gy, tile_size):
                        self._manager.lose_life()
                        pac_x, pac_y = spawn_x, spawn_y
                        pac_dir = "right"
                        break

                if len(items) == 0:
                    overlay_state = "victory"
                elif self._manager.player_lives <= 0 or time_left <= 0.0:
                    overlay_state = "game_over"

            if hasattr(renderer, "sync_map_centering"):
                renderer.sync_map_centering(maze_matrix, surface=surface, include_hud=True)

            pacman_tuple: tuple[int, int, str, int] = (
                int(pac_x),
                int(pac_y),
                pac_dir,
                pac_frame,
            )

            entities = {
                "pacman": pacman_tuple,
                "ghosts": ghosts,
                "items": items,
            }

            mlx.mlx_clear_window()
            renderer.render_frame(maze_matrix, entities)
            _draw_hud(
                surface=surface,
                renderer=renderer,
                hud=hud,
                manager=self._manager,
                level_num=self._number + 1,
                time_left=time_left,
            )
            if overlay_state == "victory":
                _draw_status_card(
                    surface,
                    f"NÍVEL {self._number + 1} COMPLETO!",
                    f"Pontos: {self._manager.player_points}  |  ENTER / ESPAÇO para avançar  |  R para repetir",
                    (80, 255, 140),
                )
            elif overlay_state == "game_over":
                _draw_status_card(
                    surface,
                    "GAME OVER",
                    f"Pontos: {self._manager.player_points}  |  R para reiniciar",
                    (255, 85, 85),
                )
            elif overlay_state == "paused":
                _draw_status_card(
                    surface,
                    "PAUSA",
                    "Carrega em P para continuar",
                    (255, 220, 90),
                )
            mlx.mlx_sync(fps)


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

        for level_idx, level in enumerate(self._levels):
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
                if hasattr(renderer, "sync_map_centering"):
                    renderer.sync_map_centering(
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

            if result == "quit":
                break

            if result == "victory":
                current_num = level_idx + 1
                if current_num >= len(self._levels):
                    _draw_status_card(
                        surface,
                        "TODOS OS NÍVEIS COMPLETOS!",
                        f"Pontuação final: {self._points}  |  Vidas: {self._lives}",
                        (90, 255, 160),
                        hold_ms=1400,
                    )
                else:
                    _draw_status_card(
                        surface,
                        f"A AVANÇAR PARA O NÍVEL {current_num + 1}",
                        f"Pontos acumulados: {self._points}  |  Vidas: {self._lives}",
                        (80, 220, 255),
                        hold_ms=900,
                    )
                continue

            if result == "game_over":
                _draw_status_card(
                    surface,
                    "FIM DE JOGO",
                    f"Pontuação final: {self._points}",
                    (255, 85, 85),
                    hold_ms=1200,
                )
                break

        return last_result
