"""Módulo de renderização responsável por traduzir o estado do jogo em chamadas gráficas da MLX."""

import os
from typing import Any, Dict, List, Optional, Tuple

import pygame

from graphics.pygame_to_MLX import (
    mlx_load_image_from_file,
    mlx_put_image_to_window,
)

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8

OVERLAY_CONFIGS: Dict[str, Tuple[str, Tuple[int, int, int], str]] = {
    "paused": ("PAUSED", (140, 220, 255), "Press P to resume"),
    "victory": ("YOU WIN!", (120, 255, 150), "SCORE {score:06d}  |  Press R to restart"),
    "game_over": ("GAME OVER", (255, 90, 90), "SCORE {score:06d}  |  Press R to retry"),
}


def _extract_cell_walls(cell: Any) -> int:
    if isinstance(cell, (int, float)):
        return int(cell)
    return int(getattr(cell, "walls", 0))


def _get_matrix_dimensions(maze_matrix: Any) -> Tuple[int, int]:
    if not isinstance(maze_matrix, (list, tuple)) or not maze_matrix:
        return 0, 0
    rows = len(maze_matrix)
    cols = max((len(r) for r in maze_matrix if isinstance(r, (list, tuple))), default=0)
    return cols, rows


class GameRenderer:
    """Gere o desenho do labirinto, Pac-Man, fantasmas e HUD na janela."""

    def __init__(self, tile_size: int = 32, hud_height: int = 58) -> None:
        self.tile_size: int = tile_size
        self.hud_height: int = hud_height
        self.maze_offset_x: int = 0
        self.maze_offset_y: int = hud_height
        self.wall_tiles: Dict[int, pygame.Surface] = {}
        self.pacman_frames: Dict[str, List[pygame.Surface]] = {}
        self.ghosts: Dict[str, pygame.Surface] = {}
        self.items: Dict[str, pygame.Surface] = {}
        self._title_font: Optional[pygame.font.Font] = None
        self._info_font: Optional[pygame.font.Font] = None

    def set_maze_centering(
        self,
        cols: int,
        rows: int,
        win_width: int,
        win_height: int,
        include_hud: bool = True,
    ) -> Tuple[int, int]:
        """Calcula e guarda (maze_offset_x, maze_offset_y) mantendo tile_size intacto."""
        maze_w = max(1, cols) * self.tile_size
        maze_h = max(1, rows) * self.tile_size
        self.maze_offset_x = max(0, (win_width - maze_w) // 2)

        if include_hud:
            play_h = max(0, win_height - self.hud_height)
            self.maze_offset_y = self.hud_height + max(0, (play_h - maze_h) // 2)
        else:
            self.maze_offset_y = max(0, (win_height - maze_h) // 2)

        return self.maze_offset_x, self.maze_offset_y

    def sync_maze_centering(
        self,
        maze_matrix: Any,
        surface: Optional[pygame.Surface] = None,
        include_hud: bool = True,
    ) -> Tuple[int, int]:
        """Atualiza a centragem com base na matriz do labirinto e na superfície atual."""
        target = surface if surface is not None else pygame.display.get_surface()
        cols, rows = _get_matrix_dimensions(maze_matrix)
        if target is None or cols <= 0 or rows <= 0:
            self.maze_offset_x = 0
            self.maze_offset_y = self.hud_height if include_hud else 0
            return self.maze_offset_x, self.maze_offset_y

        win_width, win_height = target.get_size()
        return self.set_maze_centering(
            cols=cols,
            rows=rows,
            win_width=win_width,
            win_height=win_height,
            include_hud=include_hud,
        )

    def _load_scaled_sprite(self, path: str) -> Optional[pygame.Surface]:
        if not os.path.exists(path):
            return None
        img = mlx_load_image_from_file(path)
        if not isinstance(img, pygame.Surface):
            return None
        return pygame.transform.scale(img, (self.tile_size, self.tile_size))

    def load_assets(self) -> None:
        """Carrega os sprites individuais e redimensiona-os para o tile_size."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        for i in range(9):
            sprite = self._load_scaled_sprite(
                os.path.join(base_dir, "assets", "wall", f"sprite_{i}.png")
            )
            if sprite is not None:
                self.wall_tiles[i] = sprite

        for direction in ("up", "down", "left", "right"):
            frames: List[pygame.Surface] = []
            for i in range(1, 4):
                frame = self._load_scaled_sprite(
                    os.path.join(base_dir, "assets", f"pacman-{direction}", f"{i}.png")
                )
                if frame is not None:
                    frames.append(frame)
            self.pacman_frames[direction] = frames

        for name in ("blinky", "pinky", "inky", "clyde", "blue_ghost"):
            sprite = self._load_scaled_sprite(
                os.path.join(base_dir, "assets", "ghosts", f"{name}.png")
            )
            if sprite is not None:
                self.ghosts[name] = sprite

        for item in ("dot", "strawberry", "apple"):
            sprite = self._load_scaled_sprite(
                os.path.join(base_dir, "assets", "other", f"{item}.png")
            )
            if sprite is not None:
                self.items[item] = sprite

    def _draw_cell_walls(
        self,
        target: pygame.Surface,
        col_idx: int,
        row_idx: int,
        walls: int,
        offset_x: int,
        offset_y: int,
    ) -> None:
        wall_color = (45, 95, 255)
        pattern_color = (25, 45, 110)
        thickness = max(2, self.tile_size // 10)
        half = thickness // 2

        x0 = offset_x + col_idx * self.tile_size
        y0 = offset_y + row_idx * self.tile_size
        x1 = x0 + self.tile_size
        y1 = y0 + self.tile_size

        if walls == 15:
            pygame.draw.rect(
                target,
                pattern_color,
                pygame.Rect(x0 + 2, y0 + 2, self.tile_size - 4, self.tile_size - 4),
                border_radius=4,
            )
            return

        if walls & NORTH:
            pygame.draw.line(target, wall_color, (x0 - half, y0), (x1 + half, y0), thickness)
        if walls & EAST:
            pygame.draw.line(target, wall_color, (x1, y0 - half), (x1, y1 + half), thickness)
        if walls & SOUTH:
            pygame.draw.line(target, wall_color, (x0 - half, y1), (x1 + half, y1), thickness)
        if walls & WEST:
            pygame.draw.line(target, wall_color, (x0, y0 - half), (x0, y1 + half), thickness)

    def draw_maze(
        self,
        maze_matrix: Any,
        surface: Optional[pygame.Surface] = None,
        debug: bool = False,
        offset_x: Optional[int] = None,
        offset_y: Optional[int] = None,
    ) -> None:
        """Desenha as paredes de cada célula usando a bitmask (1=N, 2=E, 4=S, 8=W)."""
        target = surface if surface is not None else pygame.display.get_surface()
        if target is None or not maze_matrix:
            return

        x_base = self.maze_offset_x if offset_x is None else offset_x
        y_base = self.maze_offset_y if offset_y is None else offset_y

        for row_idx, row in enumerate(maze_matrix):
            for col_idx, cell in enumerate(row):
                walls = _extract_cell_walls(cell)
                if debug:
                    print(f"({col_idx}, {row_idx}) walls={walls} ({walls:04b})")
                self._draw_cell_walls(target, col_idx, row_idx, walls, x_base, y_base)

    def _entity_screen_pos(self, pixel_x: int, pixel_y: int) -> Tuple[int, int]:
        # Se pixel_y já vier relativo ao topo do ecrã (inclui hud_height), ajusta sem duplicar
        y_offset = (
            self.maze_offset_y
            if self.maze_offset_y >= self.hud_height
            else self.maze_offset_y + self.hud_height
        )
        return self.maze_offset_x + pixel_x, y_offset + pixel_y

    def draw_item(self, item_name: str, pixel_x: int, pixel_y: int) -> None:
        """Desenha um item ('dot', 'strawberry', 'apple') na posição em píxeis."""
        item_img = self.items.get(item_name)
        if item_img is not None:
            sx, sy = self._entity_screen_pos(pixel_x, pixel_y)
            mlx_put_image_to_window(item_img, sx, sy)

    def draw_pacman(
        self, pixel_x: int, pixel_y: int, direction: str = "right", frame: int = 0
    ) -> None:
        """Desenha o Pac-Man tendo em conta a direção e o frame atual."""
        frames = self.pacman_frames.get(direction, [])
        if frames:
            current_frame = frames[frame % len(frames)]
            sx, sy = self._entity_screen_pos(pixel_x, pixel_y)
            mlx_put_image_to_window(current_frame, sx, sy)

    def draw_ghost(self, ghost_name: str, pixel_x: int, pixel_y: int) -> None:
        """Desenha um fantasma específico na posição em píxeis atual."""
        ghost_img = self.ghosts.get(ghost_name)
        if ghost_img is not None:
            sx, sy = self._entity_screen_pos(pixel_x, pixel_y)
            mlx_put_image_to_window(ghost_img, sx, sy)

    def _ensure_fonts(self) -> None:
        """Inicializa e guarda em cache as fontes dos overlays."""
        if not pygame.font.get_init():
            pygame.font.init()
        if self._title_font is None:
            self._title_font = pygame.font.SysFont("monospace", 28, bold=True)
        if self._info_font is None:
            self._info_font = pygame.font.SysFont("monospace", 16, bold=True)

    def draw_overlay(
        self, surface: pygame.Surface, state: str, score: int = 0
    ) -> None:
        """Desenha um overlay simples para 'paused', 'victory' ou 'game_over'."""
        self._ensure_fonts()
        assert self._title_font is not None and self._info_font is not None

        width, height = surface.get_size()
        dim = pygame.Surface((width, height), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 175))
        surface.blit(dim, (0, 0))

        title_str, title_color, sub_template = OVERLAY_CONFIGS.get(
            state, ("PAUSED", (255, 255, 255), "")
        )
        sub_str = sub_template.format(score=score) if sub_template else ""

        title_surf = self._title_font.render(title_str, True, title_color)
        sub_surf = self._info_font.render(sub_str, True, (240, 240, 240))

        play_center_y = self.hud_height + (height - self.hud_height) // 2
        surface.blit(
            title_surf,
            ((width - title_surf.get_width()) // 2, play_center_y - 34),
        )
        if sub_str:
            surface.blit(
                sub_surf,
                ((width - sub_surf.get_width()) // 2, play_center_y + 8),
            )

    def render_frame(
        self,
        surface: pygame.Surface,
        hud: Any,
        maze_matrix: Any,
        items: List[Tuple[str, int, int]],
        ghosts: List[Tuple[str, int, int]],
        pacman: Tuple[int, int, str, int],
        hud_state: Dict[str, Any],
        overlay_state: Optional[str] = None,
        debug_maze: bool = False,
    ) -> None:
        """Desenha um frame completo respeitando a ordem visual e o offset da HUD."""
        surface.fill((0, 0, 0))
        self.sync_maze_centering(maze_matrix, surface=surface, include_hud=True)
        self.draw_maze(maze_matrix, surface=surface, debug=debug_maze)

        for item_name, px, py in items:
            self.draw_item(item_name, px, py)

        for ghost_name, px, py in ghosts:
            self.draw_ghost(ghost_name, px, py)

        pac_x, pac_y, pac_dir, pac_frame = pacman
        self.draw_pacman(pac_x, pac_y, direction=pac_dir, frame=pac_frame)

        life_icon = (
            self.pacman_frames["right"][0]
            if self.pacman_frames.get("right")
            else None
        )
        hud.draw(
            surface=surface,
            score=hud_state.get("score", 0),
            highscore=hud_state.get("highscore", 0),
            lives=hud_state.get("lives", 3),
            level_num=hud_state.get("level_num", 1),
            total_levels=hud_state.get("total_levels", 1),
            time_left=hud_state.get("time_left", 0),
            life_icon=life_icon,
        )

        if overlay_state in {"paused", "victory", "game_over"}:
            self.draw_overlay(
                surface=surface,
                state=overlay_state,
                score=hud_state.get("score", 0),
            )
