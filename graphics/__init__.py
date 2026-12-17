"""Módulo graphics - ponte entre Pygame e o comportamento clássico da MLX."""

from .pygame_to_MLX import (
    mlx_init,
    mlx_new_window,
    mlx_key_hook,
    mlx_handle_events,
    mlx_loop_end,
    mlx_clear_window,
    mlx_sync,
    KEY_LEFT,
    KEY_RIGHT,
    KEY_UP,
    KEY_DOWN,
    KEY_A,
    KEY_D,
    KEY_W,
    KEY_S,
)
from .window import GameWindow

__all__ = [
    'mlx_init',
    'mlx_new_window',
    'mlx_key_hook',
    'mlx_handle_events',
    'mlx_loop_end',
    'mlx_clear_window',
    'mlx_sync',
    'KEY_LEFT',
    'KEY_RIGHT',
    'KEY_UP',
    'KEY_DOWN',
    'KEY_A',
    'KEY_D',
    'KEY_W',
    'KEY_S',
    'GameWindow',
]
