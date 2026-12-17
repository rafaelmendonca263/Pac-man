"""Módulo de renderização responsável por traduzir o estado do jogo em chamadas gráficas da MLX."""

import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from graphics.pygame_to_MLX import (
    mlx_load_image_from_file,
    mlx_put_image_to_window,
)


@dataclass
class RenderState:
    """Estado agrupado para renderização do frame."""

    maze_matrix: Any
    items: List[Tuple[str, int, int]]
    ghosts: List[Tuple[str, int, int]]
    pacman: Tuple[int, int, str, int]
    hud_state: Dict[str, Any]
    overlay_state: Optional[str] = None
    debug_maze: bool = False


class GameRenderer:
    """Gere o desenho do labirinto, pac-man, itens e fantasmas com assets individuais."""

    def __init__(self, tile_size: int = 32, hud_height: int = 58) -> None:
        """Inicializa os parâmetros e dicionários de sprites do renderer."""
        self.tile_size: int = tile_size
        self.hud_height: int = hud_height
        self.wall_tiles: Dict[int, Any] = {}
        self.pacman_frames: Dict[str, list] = {}
        self.ghosts: Dict[str, Any] = {}
        self.items: Dict[str, Any] = {}

    def load_assets(self) -> None:
        """Carrega os sprites individuais a partir da pasta assets."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # 1. Carregar as paredes (sprite_0 a sprite_8)
        for i in range(9):
            path = os.path.join(base_dir, "assets", "wall", f"sprite_{i}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.wall_tiles[i] = img
            else:
                print(f"Aviso: Não encontrou o sprite da parede em {path}")

        # 2. Carregar o Pac-Man por direções e frames
        directions = ["up", "down", "left", "right"]
        for direction in directions:
            self.pacman_frames[direction] = []
            for i in range(1, 4):
                path = os.path.join(base_dir, "assets", f"pacman-{direction}", f"{i}.png")
                if os.path.exists(path):
                    img = mlx_load_image_from_file(path)
                    if img:
                        self.pacman_frames[direction].append(img)

        # 3. Carregar os fantasmas
        ghost_names = ["blinky", "pinky", "inky", "clyde", "blue_ghost"]
        for name in ghost_names:
            path = os.path.join(base_dir, "assets", "ghosts", f"{name}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.ghosts[name] = img

        # 4. Carregar os outros itens
        other_items = ["dot", "strawberry", "apple"]
        for item in other_items:
            path = os.path.join(base_dir, "assets", "other", f"{item}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.items[item] = img

    def get_wall_sprite_index(self, cell_value: int, row_idx: int, col_idx: int) -> int:
        """Seleciona o índice de sprite (0 a 8) para cada valor/bitmask da célula."""
        _ = (row_idx, col_idx)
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

    def draw_maze(
        self,
        maze_matrix: Any,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
        debug: bool = False,
    ) -> None:
        """Desenha o labirinto suportando matrizes de int ou de Maze.Cell."""
        base_y = self.hud_height if offset_y is None else offset_y
        for row_idx, row in enumerate(maze_matrix):
            for col_idx, cell in enumerate(row):
                wall_value = getattr(cell, "walls", cell)
                if not isinstance(wall_value, int) or wall_value <= 0:
                    continue

                x = offset_x + col_idx * self.tile_size
                y = base_y + row_idx * self.tile_size
                sprite_idx = self.get_wall_sprite_index(wall_value, row_idx, col_idx)
                wall_img = self.wall_tiles.get(sprite_idx, self.wall_tiles.get(0))
                if debug:
                    print(f"Cell walls: {wall_value} -> Sprite Index: {sprite_idx}")
                if wall_img:
                    mlx_put_image_to_window(wall_img, x, y)

    def draw_item(
        self,
        item_name: str,
        pixel_x: int,
        pixel_y: int,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
    ) -> None:
        """Desenha um item na posição relativa ao labirinto centrada."""
        base_y = self.hud_height if offset_y is None else offset_y
        item_img = self.items.get(item_name)
        if item_img:
            mlx_put_image_to_window(item_img, offset_x + pixel_x, base_y + pixel_y)

    def draw_pacman(
        self,
        pixel_x: int,
        pixel_y: int,
        direction: str = "right",
        frame: int = 0,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
    ) -> None:
        """Desenha o Pac-Man na posição centrada do labirinto."""
        base_y = self.hud_height if offset_y is None else offset_y
        frames = self.pacman_frames.get(direction, [])
        if frames:
            current_frame = frames[frame % len(frames)]
            mlx_put_image_to_window(
                current_frame, offset_x + pixel_x, base_y + pixel_y
            )

    def draw_ghost(
        self,
        ghost_name: str,
        pixel_x: int,
        pixel_y: int,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
    ) -> None:
        """Desenha um fantasma na posição centrada do labirinto."""
        base_y = self.hud_height if offset_y is None else offset_y
        if ghost_name in self.ghosts:
            mlx_put_image_to_window(
                self.ghosts[ghost_name], offset_x + pixel_x, base_y + pixel_y
            )

    def render_frame(
        self,
        surface: Any,
        hud: Any,
        state: RenderState,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
    ) -> None:
        """Desenha um frame completo respeitando a ordem visual e os offsets."""
        self.draw_maze(
            state.maze_matrix,
            offset_x=offset_x,
            offset_y=offset_y,
            debug=state.debug_maze,
        )

        for item_name, px, py in state.items:
            self.draw_item(
                item_name, px, py, offset_x=offset_x, offset_y=offset_y
            )

        for ghost_name, px, py in state.ghosts:
            self.draw_ghost(
                ghost_name, px, py, offset_x=offset_x, offset_y=offset_y
            )

        pac_x, pac_y, pac_dir, pac_frame = state.pacman
        self.draw_pacman(
            pac_x,
            pac_y,
            direction=pac_dir,
            frame=pac_frame,
            offset_x=offset_x,
            offset_y=offset_y,
        )

        life_icon = (
            self.pacman_frames["right"][0]
            if self.pacman_frames.get("right")
            else None
        )
        if hud is not None:
            hud.draw(
                surface=surface,
                score=state.hud_state.get("score", 0),
                highscore=state.hud_state.get("highscore", 0),
                lives=state.hud_state.get("lives", 3),
                level_num=state.hud_state.get("level_num", 1),
                total_levels=state.hud_state.get("total_levels", 1),
                time_left=state.hud_state.get("time_left", 0),
                life_icon=life_icon,
            )
