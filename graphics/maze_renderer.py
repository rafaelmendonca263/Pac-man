from typing import TYPE_CHECKING

if TYPE_CHECKING:
  from logic.maze_builder import Maze
  from graphics.display import Display


class MazeRenderer:

  def __init__(
      self,
      display: "Display",
      wall_color: int = 0x001E60FF,
      pacgum_color: int = 0x00FACC15,
      super_pacgum_color: int = 0x00FEF08A,
  ):
    self.display = display
    self.wall_color = wall_color
    self.pacgum_color = pacgum_color
    self.super_pacgum_color = super_pacgum_color

  def draw(self, maze: "Maze | None" = None) -> None:
    target_maze = maze if maze is not None else self.display.maze
    s = self.display.cell_size
    t = self.display.wall_thickness

    for y, row in enumerate(target_maze.grid):
      for x, cell in enumerate(row):
        px = x * s
        py = y * s
        self._draw_cell_walls(cell, px, py, s, t)
        self._draw_cell_collectibles(cell, px, py, s)

  def _draw_cell_walls(self, cell, px: int, py: int, s: int, t: int) -> None:
    for wall in cell.closed_walls:
      if wall == "up":
        self.display.fill_rect(px, py, s, t, self.wall_color)
      elif wall == "down":
        self.display.fill_rect(px, py + s - t, s, t, self.wall_color)
      elif wall == "left":
        self.display.fill_rect(px, py, t, s, self.wall_color)
      elif wall == "right":
        self.display.fill_rect(px + s - t, py, t, s, self.wall_color)

  def _draw_cell_collectibles(self, cell, px: int, py: int, s: int) -> None:
    cx = px + s // 2
    cy = py + s // 2

    if cell.has_super_pacgum:
      self._fill_circle(cx, cy, max(4, s // 5), self.super_pacgum_color)
    elif cell.has_pacgum:
      self._fill_circle(cx, cy, max(2, s // 10), self.pacgum_color)

  def _fill_circle(self, cx: int, cy: int, radius: int, color: int) -> None:
    r2 = radius * radius
    for dy in range(-radius, radius + 1):
      for dx in range(-radius, radius + 1):
        if dx * dx + dy * dy <= r2:
          self.display.put_pixel(cx + dx, cy + dy, color)
