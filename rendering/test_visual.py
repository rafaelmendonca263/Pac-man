import pygame
from graphics.pygame_to_MLX import (
    mlx_clear_window,
    mlx_init,
    mlx_loop_end,
    mlx_new_window,
    mlx_sync,
)
from rendering.hud import HudRenderer
from rendering.renderer import GameRenderer

TILE_SIZE = 32
COLS = 14
ROWS = 14
HUD_HEIGHT = 58

WIDTH = COLS * TILE_SIZE  # 448 px
HEIGHT = HUD_HEIGHT + ROWS * TILE_SIZE  # 506 px

mlx_init()
mlx_new_window(WIDTH, HEIGHT, "Teste Visual: HUD + Maze + Sprites + Overlays")

renderer = GameRenderer(tile_size=TILE_SIZE, hud_height=HUD_HEIGHT)
renderer.load_assets()

hud = HudRenderer(height=HUD_HEIGHT, font_size=16)

maze_sample = [
    [15, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 15],
    [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10],
    [10, 0, 15, 0, 3, 5, 0, 0, 5, 6, 0, 15, 0, 10],
    [10, 0, 0, 0, 10, 0, 0, 0, 0, 10, 0, 0, 0, 10],
    [10, 0, 0, 0, 9, 5, 0, 0, 5, 12, 0, 0, 0, 10],
    [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10],
    [10, 0, 1, 2, 0, 0, 15, 15, 0, 0, 1, 2, 0, 10],
    [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10],
    [10, 0, 0, 0, 3, 5, 0, 0, 5, 6, 0, 0, 0, 10],
    [10, 0, 15, 0, 10, 0, 0, 0, 0, 10, 0, 15, 0, 10],
    [10, 0, 0, 0, 9, 5, 0, 0, 5, 12, 0, 0, 0, 10],
    [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10],
    [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10],
    [15, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 15],
]

items_sample = [
    ("dot", 1 * TILE_SIZE, 1 * TILE_SIZE),
    ("strawberry", 6 * TILE_SIZE, 1 * TILE_SIZE),
    ("apple", 7 * TILE_SIZE, 12 * TILE_SIZE),
]

ghosts_sample = [
    ("blinky", 6 * TILE_SIZE, 5 * TILE_SIZE),
    ("blue_ghost", 7 * TILE_SIZE, 5 * TILE_SIZE),
]

hud_state = {
    "score": 1450,
    "highscore": 999999,
    "lives": 4,
    "level_num": 1,
    "total_levels": 3,
    "time_left": 85,
}

overlay_state: str | None = None
tick = 0
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                overlay_state = None
            elif event.key == pygame.K_2:
                overlay_state = "paused"
            elif event.key == pygame.K_3:
                overlay_state = "victory"
            elif event.key == pygame.K_4:
                overlay_state = "game_over"

    tick += 1
    mlx_clear_window((0, 0, 0))

    surface = pygame.display.get_surface()
    if surface:
        pacman_state = (
            3 * TILE_SIZE,
            7 * TILE_SIZE,
            "right",
            (tick // 8) % 3,
        )
        renderer.render_frame(
            surface=surface,
            hud=hud,
            maze_matrix=maze_sample,
            items=items_sample,
            ghosts=ghosts_sample,
            pacman=pacman_state,
            hud_state=hud_state,
            overlay_state=overlay_state,
        )

    mlx_sync(30)

mlx_loop_end()
