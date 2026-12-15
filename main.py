"""Ponto de entrada principal do Pac-Man."""

import sys

import pygame

import graphics.pygame_to_MLX as mlx
from graphics import mlx_init
from logic import EventHandler, LevelManager
from parser import ArgParser, Config, ConfigParser
from rendering.hud import HudRenderer
from rendering.layout import adapt_window_to_level, compute_window_size
from rendering.menu import MainMenu
from rendering.renderer import GameRenderer


def main() -> None:
    config_file: str = ArgParser(sys.argv).parse_args()
    config: Config = ConfigParser(config_file).get_config()

    mlx_init()

    tile_size: int = 32
    hud_height: int = 58
    first_cols, first_rows = config.levels[0] if config.levels else (14, 14)
    win_width, win_height = compute_window_size(
        cols=first_cols,
        rows=first_rows,
        tile_size=tile_size,
        hud_height=hud_height,
    )

    mlx.mlx_new_window(win_width, win_height, "Pac-Man")
    surface: pygame.Surface | None = mlx.screen or pygame.display.get_surface()
    if surface is None:
        raise RuntimeError("Não foi possível obter a superfície da janela.")

    renderer = GameRenderer(tile_size=tile_size, hud_height=hud_height)
    renderer.load_assets()

    hud = HudRenderer(height=hud_height)
    event_handler = EventHandler()
    preview_manager = LevelManager(config)
    levels_list = getattr(preview_manager, "levels", [])

    menu = MainMenu(
        total_levels=len(config.levels),
        renderer=renderer,
        maze=levels_list[0] if levels_list else None,
        level_provider=lambda idx: levels_list[idx] if 0 <= idx < len(levels_list) else None,
    )

    while True:
        action, menu_settings = menu.run(surface=surface, fps=60)
        if action == "quit":
            break

        start_idx = menu_settings.get("start_level_index", 0)
        cols, rows = (
            config.levels[start_idx]
            if 0 <= start_idx < len(config.levels)
            else (first_cols, first_rows)
        )
        print("before:", surface.get_size(), pygame.display.get_surface().get_size())
        surface = adapt_window_to_level(
            cols=cols,
            rows=rows,
            tile_size=tile_size,
            hud_height=hud_height,
            current_surface=surface,
        )
        print("after:", surface.get_size(), pygame.display.get_surface().get_size(), getattr(mlx, "screen", None).get_size() if getattr(mlx, "screen", None) else None)

        level_manager = LevelManager(config)
        if 0 <= start_idx < len(level_manager.levels):
            level_manager._levels = level_manager.levels[start_idx:]

        if hasattr(renderer, "debug_maze"):
            renderer.debug_maze = menu_settings.get("debug_maze", False)

        level_manager.start_level_loop(
            surface=surface,
            renderer=renderer,
            hud=hud,
            event_handler=event_handler,
            fps=60,
        )


if __name__ == "__main__":
    main()
 