from graphics.display import Display
from graphics.maze_renderer import MazeRenderer
from logic.game_loop import LevelManager
from parser import Config


def test_levels() -> None:
  config = Config(
    highscore_filename="highscore.txt",
    levels=[(12 + i, 12 + i) for i in range(10)],
    lives=3,
    pacgum=1,
    pp_pacgum=10,
    pp_super_pacgum=50,
    pp_ghost=200,
    seed=42,
    lv_max_time=120,
)

  manager = LevelManager(config)

  for level in manager._levels:
    maze = getattr(level, "map", None) or getattr(level, "_map")
    display = Display(maze, maze_renderer=None)
    display.maze_renderer = MazeRenderer(display, wall_color=0x001E60FF)

    def _on_loop(_param=None, d: Display = display) -> int:
      d.tick()
      return 0

    display.tick()
    display.mlx.mlx_loop_hook(display.mlx_ptr, _on_loop, None)
    display.mlx.mlx_loop(display.mlx_ptr)


if __name__ == "__main__":
  test_levels()
