"""Module responsible for window management and the main graphic loop.

Handles window creation, frame rate control, and event listening.
"""

import sys
from typing import Optional
import pygame

from graphics.pygame_to_MLX import (
    mlx_init,
    mlx_new_window,
    mlx_key_hook,
    mlx_loop_end,
)


class GameWindow:
    """Class representing the main game window and its rendering loop."""

    def __init__(self, width: int, height: int, title: str) -> None:
        """Initialize the game window parameters."""
        self.width: int = width
        self.height: int = height
        self.title: str = title
        self.screen: Optional[pygame.Surface] = None
        self.clock: pygame.time.Clock = pygame.time.Clock()
        self.running: bool = True

    def setup(self) -> None:
        """Set up the MLX environment and create the window."""
        mlx_init()
        self.screen = mlx_new_window(self.width, self.height, self.title)

    def handle_input(self, key_code: int) -> None:
        """Handle keyboard input events received via hook.

        Args:
            key_code: The key code of the pressed key.
        """
        if key_code == pygame.K_ESCAPE:
            self.running = False

    def run(self) -> None:
        """Start the main game loop."""
        self.setup()

        while self.running:
            # 1. Tratar eventos de teclado e fecho de janela
            mlx_key_hook(self.handle_input)

            # 2. Limpar o ecrã (pintar de preto por defeito)
            if self.screen is not None:
                self.screen.fill((0, 0, 0))

            # 3. Atualizar a exibição no ecrã
            pygame.display.flip()

            # 4. Controlar os fotogramas por segundo (ex: 60 FPS)
            self.clock.tick(60)

        mlx_loop_end()
        sys.exit(0)
