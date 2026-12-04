"""Main game loop and entry point for Pac-Man Blueprint."""

import pygame
from graphics.Pygame_to_MLX import (
    mlx_init,
    mlx_new_window,
    mlx_key_hook,
    mlx_loop_end,
)
from maze.maze import MAZE_MATRIX
from rendering.renderer import GameRenderer
from logic.pacman import Pacman
from logic.ghost import Ghost


def handle_input(key: int, pacman: Pacman) -> None:
    """Mapeia as teclas premidas para as direções do Pac-Man."""
    if key == pygame.K_LEFT or key == pygame.K_a:
        pacman.set_direction((-1, 0))
    elif key == pygame.K_RIGHT or key == pygame.K_d:
        pacman.set_direction((1, 0))
    elif key == pygame.K_UP or key == pygame.K_w:
        pacman.set_direction((0, -1))
    elif key == pygame.K_DOWN or key == pygame.K_s:
        pacman.set_direction((0, 1))


def main() -> None:
    # 1. Inicializa o motor gráfico (wrapper MLX)
    mlx_init()
    
    # Define o tamanho da janela com base nas dimensões da matriz do labirinto
    tile_size = 24
    width = len(MAZE_MATRIX[0]) * tile_size
    height = len(MAZE_MATRIX) * tile_size
    mlx_new_window(width, height, "Pac-Man Blueprint - 42 Edition")
    
    # 2. Inicializa o renderizador e carrega os assets
    renderer = GameRenderer(tile_size=tile_size)
    renderer.load_assets("assets/spritesheet_completa.png")
    
    # 3. Instancia as entidades do jogo (Pac-Man e um Fantasma de exemplo)
    pacman = Pacman(start_x=1, start_y=1)
    ghost = Ghost(start_x=10, start_y=10, sprite_id=renderer.tiles.get('ghost', -1))
    
    # Configura o evento de teclado através do hook do wrapper
    mlx_key_hook(lambda key: handle_input(key, pacman))
    
    clock = pygame.time.Clock()
    running = True
    
    # 4. Game Loop principal
    while running:
        # Processa eventos do Pygame (fechar janela, etc.)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                handle_input(event.key, pacman)

        # Atualiza a lógica das entidades
        pacman.update(MAZE_MATRIX)
        
        # Desenha todos os elementos visuais na janela
        renderer.draw_maze(MAZE_MATRIX)
        
        px, py = pacman.get_pixel_position()
        renderer.draw_pacman(px, py)
        
        gx, gy = ghost.get_pixel_position()
        renderer.draw_ghost(gx, gy)
        
        # Mantém os 60 FPS estritos
        clock.tick(60)

    mlx_loop_end()


if __name__ == "__main__":
    main()