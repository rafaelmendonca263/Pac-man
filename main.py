"""Ponto de entrada principal do Pac-Man."""

import sys

import pygame

import graphics.pygame_to_MLX as mlx
from graphics.pygame_to_MLX import mlx_loop_end
from graphics.window import GameWindow
from logic import EventHandler, LevelManager
from parser import ArgParser, Config, ConfigParser
from rendering.hud import HudRenderer
from rendering.menu import MainMenu
from rendering.renderer import GameRenderer


def main() -> None:
    """Inicializa a configuração, a janela fullscreen, o menu e o ciclo de níveis."""
    config_file: str = ArgParser(sys.argv).parse_args()
    config: Config = ConfigParser(config_file).get_config()

    tile_size: int = 32
    hud_height: int = 58

    window = GameWindow.from_levels(
        levels=config.levels,
        tile_size=tile_size,
        hud_height=hud_height,
        title="Pac-Man",
    )
    if window.setup(fullscreen=True) is None:
        raise RuntimeError("Não foi possível inicializar a janela em fullscreen.")

    surface: pygame.Surface | None = (
        window.screen or mlx.screen or pygame.display.get_surface()
    )
    if surface is None:
        raise RuntimeError("Não foi possível obter a superfície da janela.")

    renderer = GameRenderer(tile_size=tile_size, hud_height=hud_height)
    renderer.load_assets()

    hud = HudRenderer(height=hud_height)
    event_handler = EventHandler()

    preview_manager = LevelManager(config)
    levels_list = getattr(
        preview_manager, "_levels", getattr(preview_manager, "levels", [])
    )

    menu = MainMenu(
        total_levels=len(config.levels),
        renderer=renderer,
        maze=levels_list[0] if levels_list else None,
        level_provider=lambda idx: (
            levels_list[idx] if 0 <= idx < len(levels_list) else None
        ),
    )

    while True:
        action, menu_settings = menu.run(surface=surface, fps=60)
        if action == "quit":
            break

        start_idx = menu_settings.get("start_level_index", 0)
        level_manager = LevelManager(config)
        available_levels = getattr(
            level_manager, "_levels", getattr(level_manager, "levels", [])
        )
        if 0 <= start_idx < len(available_levels) and hasattr(
            level_manager, "_levels"
        ):
            level_manager._levels = available_levels[start_idx:]

        if hasattr(renderer, "debug_maze"):
            renderer.debug_maze = menu_settings.get("debug_maze", False)

        level_manager.start_level_loop(
            surface=surface,
            renderer=renderer,
            hud=hud,
            event_handler=event_handler,
            fps=60,
        )

    mlx_loop_end()


if __name__ == "__main__":
    main()
