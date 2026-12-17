import sys
from parser import ArgParser, Config, ConfigParser
from graphics.pygame_to_MLX import mlx_handle_events, mlx_loop_end
from graphics.window import GameWindow
from rendering.display import build_level_render_state, display_game_frame
from rendering.hud import HudRenderer
from rendering.renderer import GameRenderer


def main() -> None:
    arg_parser: ArgParser = ArgParser(sys.argv)
    config_file: str = arg_parser.parse_args()

    config_parser: ConfigParser = ConfigParser(config_file)
    config: Config = config_parser.get_config()

    tile_size: int = 32
    hud_height: int = 58

    window = GameWindow.from_levels(
        levels=config.levels,
        tile_size=tile_size,
        hud_height=hud_height,
        title="Pac-Man",
    )
    if window.setup(fullscreen=True) is None:
        raise RuntimeError("Falha ao inicializar a janela em fullscreen.")

    renderer = GameRenderer(tile_size=tile_size, hud_height=hud_height)
    renderer.load_assets()
    hud = HudRenderer(height=hud_height)

    # Importa o LevelManager do logic quando fores correr o jogo
    from logic.level import LevelManager

    manager = LevelManager(config)
    current_level = manager._levels[0] if manager._levels else None

    running: bool = True
    while running:
        running = mlx_handle_events(running)
        if not running:
            break

        if current_level is not None:
            state = build_level_render_state(
                level=current_level,
                tile_size=tile_size,
                total_levels=len(config.levels),
                max_time=config.lv_max_time,
            )
            display_game_frame(
                window=window,
                renderer=renderer,
                hud=hud,
                state=state,
                fps=60,
            )

    mlx_loop_end()


if __name__ == "__main__":
    main()
