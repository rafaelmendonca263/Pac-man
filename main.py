"""Main game loop and entry point for Pac-Man Blueprint."""

import pygame
from graphics.pygame_to_MLX import (
    mlx_init,
    mlx_new_window,
    mlx_key_hook,
    mlx_handle_events,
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


def get_direction_string(direction_vector) -> str:
    """Converte o vetor de direção do Pac-Man na string correspondente à pasta de assets."""
    if direction_vector == (-1, 0):
        return 'left'
    elif direction_vector == (1, 0):
        return 'right'
    elif direction_vector == (0, -1):
        return 'up'
    elif direction_vector == (0, 1):
        return 'down'
    return 'right'


def main() -> None:
    mlx_init()
    
    tile_size = 32
    width = len(MAZE_MATRIX[0]) * tile_size
    height = len(MAZE_MATRIX) * tile_size
    mlx_new_window(width, height, "Pac-Man Blueprint - 42 Edition")
    
    renderer = GameRenderer(tile_size=tile_size)
    renderer.load_assets()
    
    pacman = Pacman(start_x=1, start_y=1)
    ghost = Ghost(start_x=10, start_y=10)
    
    mlx_key_hook(lambda key: handle_input(key, pacman))
    
    clock = pygame.time.Clock()
    running = True
    frame_counter = 0
    
    while running:
        running = mlx_handle_events(running)

        # 1. Limpa o ecrã pintando tudo de preto para apagar o rasto anterior
        # 1. Limpa o ecrã com preto para apagar o rasto anterior
        screen = pygame.display.get_surface()
        if screen:
            screen.fill((0, 0, 0))

        # 2. Atualiza a lógica
        pacman.update(MAZE_MATRIX)
        
        frame_counter += 1
        animation_frame = (frame_counter // 10) % 3
        current_dir = get_direction_string(pacman.get_direction())

        # 3. Desenha os elementos de novo pela ordem correta
        renderer.draw_maze(MAZE_MATRIX)
        
        px, py = pacman.get_pixel_position()
        renderer.draw_pacman(px, py, direction=current_dir, frame=animation_frame)
        
        gx, gy = ghost.get_pixel_position()
        renderer.draw_ghost('blinky', gx, gy)
        
        pygame.display.flip()
        clock.tick(60)

    mlx_loop_end()


if __name__ == "__main__":
    main()
