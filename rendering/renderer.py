"""Módulo de renderização responsável por traduzir o estado do jogo em chamadas gráficas da MLX."""

import os
import pygame
from typing import Dict, List, Any
from graphics.pygame_to_MLX import (
    mlx_put_image_to_window,
    mlx_load_image_from_file,
)


class GameRenderer:
    """Gere o desenho do labirinto, pac-man e fantasmas na janela com assets individuais (32x32)."""

    def __init__(self, tile_size: int = 32) -> None:
        self.tile_size: int = tile_size
        self.wall_tiles: Dict[int, Any] = {}
        self.pacman_frames: Dict[str, list] = {}
        self.ghosts: Dict[str, Any] = {}
        self.items: Dict[str, Any] = {}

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

    def draw_maze(self, maze_matrix) -> None:
        """Percorre a matriz de inteiros e desenha o sprite de parede correto."""
        for row_idx, row in enumerate(maze_matrix):
            for col_idx, cell in enumerate(row):
                x = col_idx * self.tile_size
                y = row_idx * self.tile_size

                # Se for parede (valor maior que 0)
                if cell > 0:
                    sprite_idx = self.get_wall_sprite_index(cell, row_idx, col_idx)
                    wall_img = self.wall_tiles.get(sprite_idx, self.wall_tiles.get(0))
                    print(f"Cell value: {cell} -> Sprite Index: {sprite_idx}")
                    if wall_img:
                        mlx_put_image_to_window(wall_img, x, y)

    def draw_pacman(self, pixel_x: int, pixel_y: int, direction: str = 'right', frame: int = 0) -> None:
        """Desenha o Pac-Man tendo em conta a direção para carregar a pasta certa."""
        frames = self.pacman_frames.get(direction, [])
        if frames:
            current_frame = frames[frame % len(frames)]
            mlx_put_image_to_window(current_frame, pixel_x, pixel_y)

    def draw_ghost(self, ghost_name: str, pixel_x: int, pixel_y: int) -> None:
        """Desenha um fantasma específico na posição de píxeis atual."""
        if ghost_name in self.ghosts:
            mlx_put_image_to_window(self.ghosts[ghost_name], pixel_x, pixel_y)
