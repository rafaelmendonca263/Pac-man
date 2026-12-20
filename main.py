"""Main game loop and entry point for Pac-Man Blueprint."""

from graphics.pygame_to_MLX import (
    mlx_init,
    mlx_new_window,
    mlx_key_hook,
    mlx_handle_events,
    mlx_loop_end,
    mlx_clear_window,
    mlx_sync,
    KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN,
    KEY_A, KEY_D, KEY_W, KEY_S,
)
from logic.maze_builder import Maze
from rendering.renderer import GameRenderer
from logic.pacman import Pacman
from logic.ghost import Ghost

maze = Maze()
MAZE_MATRIX = [[cell.walls for cell in row] for row in maze.grid]

print(f"Linhas do labirinto: {len(MAZE_MATRIX)}")
print(f"Colunas do labirinto: {len(MAZE_MATRIX[0])}")


def handle_input(key: int, pacman: Pacman) -> None:
    """Mapeia as teclas premidas para as direções do Pac-Man usando as constantes da MLX."""
    if key == KEY_LEFT or key == KEY_A:
        pacman.set_direction((-1, 0))
    elif key == KEY_RIGHT or key == KEY_D:
        pacman.set_direction((1, 0))
    elif key == KEY_UP or key == KEY_W:
        pacman.set_direction((0, -1))
    elif key == KEY_DOWN or key == KEY_S:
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
    print("DEBUG: A inicializar MLX...")
    mlx_init()
    
    tile_size = 32
    width = len(MAZE_MATRIX[0]) * tile_size
    height = len(MAZE_MATRIX) * tile_size
    
    print("DEBUG: A criar janela...")
    mlx_new_window(width, height, "Pac-Man Blueprint - 42 Edition")
    
    print("DEBUG: A instanciar renderer...")
    renderer = GameRenderer(tile_size=tile_size)
    
    print("DEBUG: A carregar assets...")
    renderer.load_assets()
    
    print("DEBUG: A instanciar entidades...")
    pacman = Pacman(start_x=1, start_y=1)
    ghost = Ghost(start_x=10, start_y=10)
    
    mlx_key_hook(lambda key: handle_input(key, pacman))
    
    print("DEBUG: A entrar no loop principal...")
    running = True
    frame_counter = 0
    
    while running:
        running = mlx_handle_events(running)
        mlx_clear_window()

        frame_counter += 1
        animation_frame = (frame_counter // 10) % 3
        current_dir = get_direction_string(pacman.get_direction())

        renderer.draw_maze(MAZE_MATRIX)
        
        px, py = pacman.get_pixel_position()
        renderer.draw_pacman(px, py, direction=current_dir, frame=animation_frame)
        
        gx, gy = ghost.get_pixel_position()
        renderer.draw_ghost('blinky', gx, gy)
        
        mlx_sync(60)

    mlx_loop_end()


if __name__ == "__main__":
    main()
