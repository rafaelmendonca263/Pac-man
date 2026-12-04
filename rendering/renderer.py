"""Módulo de renderização responsável por traduzir o estado do jogo em chamadas gráficas da MLX."""

from typing import Dict, List, Tuple
from graphics.Pygame_to_MLX import (
    mlx_load_spritesheet,
    mlx_get_tile_from_sheet,
    mlx_put_image_to_window,
)


class GameRenderer:
    """Gere o desenho do labirinto, pac-man e fantasmas na janela."""

    def __init__(self, tile_size: int = 24) -> None:
        self.tile_size: int = tile_size
        self.spritesheet = None
        self.tiles: Dict[str, int] = {}

    def load_assets(self, path: str) -> None:
        """Carrega a spritesheet e define os IDs para os tiles."""
        self.spritesheet = mlx_load_spritesheet(path)
        
        # Mapeia IDs para os diferentes elementos visuais baseados na spritesheet
        # (Exemplo de IDs abstratos fornecidos pelo wrapper)
        self.tiles['wall'] = mlx_get_tile_from_sheet(self.spritesheet, 0, 0, self.tile_size)
        self.tiles['path'] = mlx_get_tile_from_sheet(self.spritesheet, 1, 0, self.tile_size)
        self.tiles['pacman'] = mlx_get_tile_from_sheet(self.spritesheet, 2, 0, self.tile_size)
        self.tiles['ghost'] = mlx_get_tile_from_sheet(self.spritesheet, 3, 0, self.tile_size)

    def draw_maze(self, maze_matrix: List[List[int]]) -> None:
        """Percorre a matriz simplificada e desenha as paredes e caminhos."""
        for y, row in enumerate(maze_matrix):
            for x, cell in enumerate(row):
                pos_x = x * self.tile_size
                pos_y = y * self.tile_size
                
                if cell == 1:
                    # Desenha parede
                    mlx_put_image_to_window(self.tiles['wall'], pos_x, pos_y)
                else:
                    # Desenha espaço livre / caminho
                    mlx_put_image_to_window(self.tiles['path'], pos_x, pos_y)

    def draw_pacman(self, pixel_x: int, pixel_y: int) -> None:
        """Desenha o Pac-Man na posição de píxeis atual."""
        mlx_put_image_to_window(self.tiles['pacman'], pixel_x, pixel_y)

    def draw_ghost(self, pixel_x: int, pixel_y: int) -> None:
        """Desenha um fantasma na posição de píxeis atual."""
        mlx_put_image_to_window(self.tiles['ghost'], pixel_x, pixel_y)
