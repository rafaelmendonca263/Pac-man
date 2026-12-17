"""Módulo responsável pela gestão da janela principal em fullscreen e centragem de níveis."""

import sys
from typing import Optional, Sequence, Tuple
import pygame

import graphics.pygame_to_MLX as mlx
from graphics.pygame_to_MLX import (
    mlx_init,
    mlx_new_window,
    mlx_key_hook,
    mlx_loop_end,
)
from rendering.layout import compute_window_size


class GameWindow:
    """Representa a janela fullscreen do jogo e calcula offsets para labirintos variados."""

    def __init__(self, width: int, height: int, title: str = "Pac-Man") -> None:
        """Inicializa os parâmetros da janela."""
        self.width: int = width
        self.height: int = height
        self.title: str = title
        self.screen: Optional[pygame.Surface] = None
        self.clock: pygame.time.Clock = pygame.time.Clock()
        self.running: bool = True

    @classmethod
    def from_levels(
        cls,
        levels: Sequence[Tuple[int, int]],
        tile_size: int = 32,
        hud_height: int = 58,
        title: str = "Pac-Man",
    ) -> "GameWindow":
        """Cria uma instância com dimensões base no maior nível configurado."""
        if levels:
            max_cols = max(cols for cols, _ in levels)
            max_rows = max(rows for _, rows in levels)
        else:
            max_cols, max_rows = (14, 14)

        win_width, win_height = compute_window_size(
            cols=max_cols,
            rows=max_rows,
            tile_size=tile_size,
            hud_height=hud_height,
        )
        return cls(width=win_width, height=win_height, title=title)

    def setup(self, fullscreen: bool = True) -> Optional[pygame.Surface]:
        """Inicializa a ponte MLX e cria a janela em fullscreen uma única vez."""
        mlx_init()
        mlx_new_window(self.width, self.height, self.title, fullscreen=fullscreen)
        self.screen = mlx.screen
        if self.screen is not None:
            self.width = self.screen.get_width()
            self.height = self.screen.get_height()
        return self.screen

    def get_level_offset(
        self,
        cols: int,
        rows: int,
        tile_size: int = 32,
        hud_height: int = 58,
    ) -> Tuple[int, int]:
        """Calcula o offset (x, y) para centrar um nível na janela fullscreen."""
        win_w = self.screen.get_width() if self.screen is not None else self.width
        win_h = self.screen.get_height() if self.screen is not None else self.height

        maze_width = cols * tile_size
        maze_height = rows * tile_size
        playable_height = max(0, win_h - hud_height)

        offset_x = max(0, (win_w - maze_width) // 2)
        offset_y = hud_height + max(0, (playable_height - maze_height) // 2)
        return offset_x, offset_y

    def adapt_to_level(
        self,
        cols: int,
        rows: int,
        tile_size: int = 32,
        hud_height: int = 58,
    ) -> Optional[pygame.Surface]:
        """Mantém a janela fullscreen sem recriar o display entre níveis."""
        _ = (cols, rows, tile_size, hud_height)
        if self.screen is None:
            self.screen = mlx.screen
        return self.screen

    def handle_input(self, key_code: int) -> None:
        """Trata eventos de teclado recebidos via hook."""
        if key_code == pygame.K_ESCAPE:
            self.running = False

    def run(self) -> None:
        """Executa um loop standalone da janela, caso seja usado isoladamente."""
        self.setup()

        while self.running:
            mlx_key_hook(self.handle_input)

            if self.screen is not None:
                self.screen.fill((0, 0, 0))

            pygame.display.flip()
            self.clock.tick(60)

        mlx_loop_end()
        sys.exit(0)
