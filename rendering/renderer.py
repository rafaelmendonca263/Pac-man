"""Módulo de renderização responsável por traduzir o estado do jogo em chamadas gráficas da MLX."""

import os
import pygame
from typing import Dict, Any, List, Tuple, Optional
from graphics.pygame_to_MLX import (
    mlx_put_image_to_window,
    mlx_load_image_from_file,
)


class GameRenderer:
    """Gere o desenho do labirinto, pac-man e fantasmas na janela com assets individuais (32x32)."""

    def __init__(self, tile_size: int = 32, hud_height: int = 58) -> None:
        self.tile_size: int = tile_size
        self.hud_height: int = hud_height
        self.wall_tiles: Dict[int, Any] = {}
        self.pacman_frames: Dict[str, list] = {}
        self.ghosts: Dict[str, Any] = {}
        self.items: Dict[str, Any] = {}
        self._title_font: Optional[pygame.font.Font] = None
        self._info_font: Optional[pygame.font.Font] = None

    def load_assets(self) -> None:
        """Carrega os sprites individuais e redimensiona-os automaticamente para o tile_size."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # 1. Carregar as paredes (sprite_0 a sprite_8)
        for i in range(9):
            path = os.path.join(base_dir, "assets", "wall", f"sprite_{i}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.wall_tiles[i] = pygame.transform.scale(img, (self.tile_size, self.tile_size))
            else:
                print(f"Aviso: Não encontrou o sprite da parede em {path}")

        # 2. Carregar o Pac-Man por direções e frames
        directions = ['up', 'down', 'left', 'right']
        for direction in directions:
            self.pacman_frames[direction] = []
            for i in range(1, 4):
                path = os.path.join(base_dir, "assets", f"pacman-{direction}", f"{i}.png")
                if os.path.exists(path):
                    img = mlx_load_image_from_file(path)
                    if img:
                        scaled_img = pygame.transform.scale(img, (self.tile_size, self.tile_size))
                        self.pacman_frames[direction].append(scaled_img)

        # 3. Carregar os fantasmas
        ghost_names = ['blinky', 'pinky', 'inky', 'clyde', 'blue_ghost']
        for name in ghost_names:
            path = os.path.join(base_dir, "assets", "ghosts", f"{name}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.ghosts[name] = pygame.transform.scale(img, (self.tile_size, self.tile_size))

        # 4. Carregar os outros itens
        other_items = ['dot', 'strawberry', 'apple']
        for item in other_items:
            path = os.path.join(base_dir, "assets", "other", f"{item}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.items[item] = pygame.transform.scale(img, (self.tile_size, self.tile_size))

    def get_wall_sprite_index(self, cell_value: int, row_idx: int, col_idx: int) -> int:
        """Seleciona o índice de sprite (0 a 8) para cada valor/bitmask da célula."""
        if cell_value <= 0:
            return 0

        match cell_value:
            case 15:
                return 8  # bloco / padrão completo
            case 1 | 2 | 4 | 8:
                return 2  # 1 bit ativo
            case 3 | 6 | 9 | 12:
                return 4  # 2 bits ativos (cantos)
            case 5 | 10:
                return 1  # 2 bits opostos (linhas)
            case 7 | 11 | 13 | 14:
                return 8  # 3 bits ativos (junção)
            case _:
                return 0

    def draw_maze(self, maze_matrix, debug: bool = False) -> None:
        """Percorre a matriz de inteiros e desenha o sprite de parede correto."""
        for row_idx, row in enumerate(maze_matrix):
            for col_idx, cell in enumerate(row):
                x = col_idx * self.tile_size
                y = self.hud_height + row_idx * self.tile_size
                if cell > 0:
                    sprite_idx = self.get_wall_sprite_index(cell, row_idx, col_idx)
                    wall_img = self.wall_tiles.get(sprite_idx, self.wall_tiles.get(0))
                    if debug:
                        print(f"Cell value: {cell} -> Sprite Index: {sprite_idx}")
                    if wall_img:
                        mlx_put_image_to_window(wall_img, x, y)

    def draw_item(self, item_name: str, pixel_x: int, pixel_y: int) -> None:
        """Desenha um item ('dot', 'strawberry', 'apple') na posição em píxeis."""
        item_img = self.items.get(item_name)
        if item_img:
            mlx_put_image_to_window(item_img, pixel_x, pixel_y + self.hud_height)

    def draw_pacman(self, pixel_x: int, pixel_y: int, direction: str = 'right', frame: int = 0) -> None:
        """Desenha o Pac-Man tendo em conta a direção para carregar a pasta certa."""
        frames = self.pacman_frames.get(direction, [])
        if frames:
            current_frame = frames[frame % len(frames)]
            mlx_put_image_to_window(current_frame, pixel_x, pixel_y + self.hud_height)

    def draw_ghost(self, ghost_name: str, pixel_x: int, pixel_y: int) -> None:
        """Desenha um fantasma específico na posição de píxeis atual."""
        if ghost_name in self.ghosts:
            mlx_put_image_to_window(self.ghosts[ghost_name], pixel_x, pixel_y + self.hud_height)

    def _ensure_fonts(self) -> None:
        """Inicializa e guarda em cache as fontes dos overlays."""
        if not pygame.font.get_init():
            pygame.font.init()
        if self._title_font is None:
            self._title_font = pygame.font.SysFont("monospace", 28, bold=True)
        if self._info_font is None:
            self._info_font = pygame.font.SysFont("monospace", 16, bold=True)

    def draw_overlay(self, surface: pygame.Surface, state: str, score: int = 0) -> None:
        """Desenha um overlay simples para 'paused', 'victory' ou 'game_over'."""
        self._ensure_fonts()
        width, height = surface.get_size()

        dim = pygame.Surface((width, height), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 175))
        surface.blit(dim, (0, 0))

        configs = {
            "paused": ("PAUSED", (140, 220, 255), "Press P to resume"),
            "victory": ("YOU WIN!", (120, 255, 150), f"SCORE {score:06d}  |  Press R to restart"),
            "game_over": ("GAME OVER", (255, 90, 90), f"SCORE {score:06d}  |  Press R to retry"),
        }
        title_str, title_color, sub_str = configs.get(
            state, ("PAUSED", (255, 255, 255), "")
        )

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
        maze_matrix,
        items: List[Tuple[str, int, int]],
        ghosts: List[Tuple[str, int, int]],
        pacman: Tuple[int, int, str, int],
        hud_state: Dict[str, Any],
        overlay_state: Optional[str] = None,
        debug_maze: bool = False,
    ) -> None:
        """Desenha um frame completo respeitando a ordem visual e o offset da HUD."""
        self.draw_maze(maze_matrix, debug=debug_maze)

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
