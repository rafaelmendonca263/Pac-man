import pygame
import sys


class EventHandler:
    @staticmethod
    def handle_global_events() -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

    @staticmethod
    def handle_keybinds() -> dict[str, bool]:
        keys = pygame.key.get_pressed()

        return {
            "up": keys[pygame.K_w] or keys[pygame.K_UP],
            "right": keys[pygame.K_d] or keys[pygame.K_RIGHT],
            "down": keys[pygame.K_s] or keys[pygame.K_DOWN],
            "left": keys[pygame.K_a] or keys[pygame.K_LEFT]
        }
