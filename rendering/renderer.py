"""Módulo de renderização responsável por traduzir o estado do jogo em chamadas gráficas da MLX."""

import os
from typing import Dict, List
from graphics.pygame_to_MLX import (
    mlx_put_image_to_window,
    # Nota: substitui pela função exata do teu wrapper que carrega uma imagem por caminho (ex: mlx_xpm_file_to_image ou equivalente)
    mlx_load_image_from_file, 
)


class GameRenderer:
    """Gere o desenho do labirinto, pac-man e fantasmas na janela com assets individuais (32x32)."""

    def __init__(self, tile_size: int = 32) -> None:
        self.tile_size: int = tile_size
        self.wall_tiles: Dict[int, int] = {}
        self.pacman_frames: List[int] = []
        self.ghosts: Dict[str, int] = {}
        self.items: Dict[str, int] = {}

    def load_assets(self) -> None:
        """Carrega os sprites individuais organizados por pastas."""
        
        # 1. Carregar as paredes (sprite_0 a sprite_8)
        for i in range(9):
            path = f"assets/walls/sprite_{i}.png"
            if os.path.exists(path):
                self.wall_tiles[i] = mlx_load_image_from_file(path)

        # 2. Carregar o Pac-Man por direções e frames
        directions = ['up', 'down', 'left', 'right']
        self.pacman_frames = {}
        for direction in directions:
            self.pacman_frames[direction] = []
            for i in range(1, 4):  # Exemplo assumindo 3 frames por direção
                path = f"assets/pacman-{direction}/{i}.png"
                if os.path.exists(path):
                    self.pacman_frames[direction].append(mlx_load_image_from_file(path))

        # 3. Carregar os fantasmas da pasta ghosts
        ghost_names = ['blinky', 'pinky', 'inky', 'clyde', 'blue_ghost']
        for name in ghost_names:
            path = f"assets/ghosts/{name}.png"
            if os.path.exists(path):
                self.ghosts[name] = mlx_load_image_from_file(path)

        # 4. Carregar os elementos da pasta other (pontos, frutas, etc.)
        other_items = ['dot', 'strawberry', 'apple']
        self.items = {}
        for item in other_items:
            path = f"assets/other/{item}.png"
            if os.path.exists(path):
                self.items[item] = mlx_load_image_from_file(path)

    def draw_maze(self, maze_matrix: List[List[int]]) -> None:
        """Percorre a matriz do labirinto e desenha os tiles de parede corretos (32x32)."""
        for y, row in enumerate(maze_matrix):
            for x, cell_id in enumerate(row):
                pos_x = x * self.tile_size
                pos_y = y * self.tile_size
                
                # Se o ID da célula corresponder a uma parede carregada, desenha-a
                if cell_id in self.wall_tiles:
                    mlx_put_image_to_window(self.wall_tiles[cell_id], pos_x, pos_y)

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
