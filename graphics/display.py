from typing import TYPE_CHECKING
from mlx import Mlx

if TYPE_CHECKING:
  from logic.maze_builder import Maze
  from graphics.maze_renderer import MazeRenderer


class Display:

  def __init__(
      self,
      maze: "Maze",
      maze_renderer: "MazeRenderer",
      cell_size: int = 40,
      wall_thickness: int = 5,
  ):
    self.maze = maze
    self.maze_renderer = maze_renderer
    self.cell_size = cell_size
    self.wall_thickness = wall_thickness

    cols, rows = self.maze.size
    self.width = cols * self.cell_size + self.wall_thickness
    self.height = rows * self.cell_size + self.wall_thickness

    self.mlx = Mlx()
    self.mlx_ptr = self.mlx.mlx_init()
    self.win_ptr = self.mlx.mlx_new_window(
        self.mlx_ptr, self.width, self.height, "pac-man"
    )
    self.img_ptr = self.mlx.mlx_new_image(
        self.mlx_ptr, self.width, self.height
    )
    self.buf, self.bpp, self.size_line, self.endian = self.mlx.mlx_get_data_addr(
        self.img_ptr
    )
    self.bytes_per_pixel = self.bpp // 8

  def clear(self, color: int = 0x00000000) -> None:
    self.fill_rect(0, 0, self.width, self.height, color)

  def put_pixel(self, x: int, y: int, color: int) -> None:
    if x < 0 or y < 0 or x >= self.width or y >= self.height:
      return
    offset = y * self.size_line + x * self.bytes_per_pixel
    self.buf[offset] = color & 0xFF
    self.buf[offset + 1] = (color >> 8) & 0xFF
    self.buf[offset + 2] = (color >> 16) & 0xFF
    if self.bytes_per_pixel == 4:
      self.buf[offset + 3] = 0xFF

  def fill_rect(self, x: int, y: int, w: int, h: int, color: int) -> None:
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(self.width, x + w)
    y1 = min(self.height, y + h)
    for py in range(y0, y1):
      for px in range(x0, x1):
        self.put_pixel(px, py, color)

  def present(self) -> None:
    self.mlx.mlx_put_image_to_window(
        self.mlx_ptr, self.win_ptr, self.img_ptr, 0, 0
    )

  def tick(self) -> None:
    self.clear(0x00000000)
    self.maze_renderer.draw(self.maze)
    self.present()
