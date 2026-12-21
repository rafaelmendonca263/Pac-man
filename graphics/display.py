from mlx import Mlx
import time

class Display:
    def __init__(self):
        self.mlx = Mlx()
        self.mlx_ptr = self.mlx.mlx_init()  # None on failure
        self.win_ptr = self.mlx.mlx_new_window(self.mlx_ptr, 500, 500, "pac-man")

smth = Display()
time.sleep(5)
