"""Funções visuais de dimensionamento de janela e centragem do labirinto."""

from typing import Tuple

import pygame

import graphics.pygame_to_MLX as mlx


def compute_window_size(
    cols: int,
    rows: int,
    tile_size: int = 32,
    hud_height: int = 58,
    min_width: int = 320,
    min_height: int = 240,
) -> Tuple[int, int]:
    """Calcula (width, height) necessários para um labirinto com grelha (cols x rows)."""
    safe_cols = max(1, int(cols))
    safe_rows = max(1, int(rows))
    width = max(min_width, safe_cols * tile_size)
    height = max(min_height, hud_height + safe_rows * tile_size)
    return width, height


def adapt_window_to_level(
    cols: int,
    rows: int,
    tile_size: int,
    hud_height: int,
    current_surface: pygame.Surface,
) -> pygame.Surface:
    """Adapta o tamanho da janela ao nível atual mantendo o tile_size intacto."""
    target_w, target_h = compute_window_size(
        cols=cols,
        rows=rows,
        tile_size=tile_size,
        hud_height=hud_height,
    )
    if current_surface.get_size() != (target_w, target_h):
        new_surf = pygame.display.set_mode((target_w, target_h))
        if hasattr(mlx, "screen"):
            mlx.screen = new_surf
        return new_surf
    return current_surface


def compute_centered_offset(
    cols: int,
    rows: int,
    tile_size: int,
    win_width: int,
    win_height: int,
    hud_height: int = 58,
    include_hud: bool = True,
) -> Tuple[int, int]:
    """Calcula (offset_x, offset_y) mantendo tile_size intacto; sobras ficam a preto."""
    maze_w = max(1, cols) * tile_size
    maze_h = max(1, rows) * tile_size
    offset_x = max(0, (win_width - maze_w) // 2)

    if include_hud:
        play_h = max(0, win_height - hud_height)
        offset_y = hud_height + max(0, (play_h - maze_h) // 2)
    else:
        offset_y = max(0, (win_height - maze_h) // 2)

    return offset_x, offset_y
