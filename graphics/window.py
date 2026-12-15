"""Módulo responsável pela gestão da janela e do loop gráfico principal."""

import sys
from typing import Optional

import pygame

import graphics.pygame_to_MLX as mlx
from graphics.pygame_to_MLX import (
    mlx_init,
    mlx_key_hook,
    mlx_loop_end,
    mlx_new_window,
)
from rendering.layout import compute_window_size


class GameWindow:
    """Classe que representa a janela principal do jogo."""

    def __init__(self, width: int, height: int, title: str) -> None:
        self.width: int = width
        self.height: int = height
        self.title: str = title
        self.screen: Optional[pygame.Surface] = None
        self.clock: pygame.time.Clock = pygame.time.Clock()
        self.running: bool = True

    def _sync_screen(self) -> Optional[pygame.Surface]:
        surf = mlx.screen if isinstance(mlx.screen, pygame.Surface) else pygame.display.get_surface()
        self.screen = surf
        return surf

    def setup(self) -> None:
        """Inicializa o ambiente MLX, cria a janela e regista os hooks."""
        mlx_init()
        mlx_new_window(self.width, self.height, self.title)
        self._sync_screen()
        mlx_key_hook(self.handle_input)

    def resize(self, width: int, height: int) -> Optional[pygame.Surface]:
        """Redimensiona a janela se o tamanho mudar e mantém mlx.screen sincronizado."""
        if (width, height) != (self.width, self.height):
            self.width = width
            self.height = height
            mlx_new_window(self.width, self.height, self.title)
        return self._sync_screen()

    def adapt_to_level(
        self,
        cols: int,
        rows: int,
        tile_size: int = 32,
        hud_height: int = 58,
    ) -> Optional[pygame.Surface]:
        """Adapta a janela às dimensões reais de um nível mantendo tile_size intacto."""
        target_w, target_h = compute_window_size(
            cols=cols,
            rows=rows,
            tile_size=tile_size,
            hud_height=hud_height,
        )
        return self.resize(target_w, target_h)

    def handle_input(self, key_code: int) -> None:
        """Trata eventos de teclado recebidos via hook."""
        if key_code == pygame.K_ESCAPE:
            self.running = False

    def run(self) -> None:
        """Inicia o loop base da janela."""
        self.setup()

        while self.running:
            surf = self._sync_screen()
            if surf is not None:
                surf.fill((0, 0, 0))

            pygame.display.flip()
            self.clock.tick(60)

        mlx_loop_end()
        sys.exit(0)
