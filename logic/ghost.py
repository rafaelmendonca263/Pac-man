"""Classe temporária para o Fantasma."""

class Ghost:
    def __init__(self, start_x: int, start_y: int) -> None:
        self.x = start_x
        self.y = start_y

    def get_pixel_position(self):
        return self.x * 32, self.y * 32