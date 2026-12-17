import sys
import pygame


class EventHandler:
    def __init__(self) -> None:
        self._events: list[pygame.event.Event] = []

    def poll_events(self) -> list[pygame.event.Event]:
        self._events = pygame.event.get()
        return self._events

    def handle_global_events(self, events: list[pygame.event.Event] | None = None) -> None:
        event_list = events if events is not None else self._events or pygame.event.get()
        for event in event_list:
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

    def handle_keybinds(self) -> dict[str, bool]:
        keys = pygame.key.get_pressed()

        return {
<<<<<<< Updated upstream
            "up": keys[pygame.K_w] or keys[pygame.K_UP],
            "right": keys[pygame.K_d] or keys[pygame.K_RIGHT],
            "down": keys[pygame.K_s] or keys[pygame.K_DOWN],
            "left": keys[pygame.K_a] or keys[pygame.K_LEFT]
=======
            "up": bool(keys[pygame.K_w] or keys[pygame.K_UP]),
            "down": bool(keys[pygame.K_s] or keys[pygame.K_DOWN]),
            "left": bool(keys[pygame.K_a] or keys[pygame.K_LEFT]),
            "right": bool(keys[pygame.K_d] or keys[pygame.K_RIGHT]),
            "escape": bool(keys[pygame.K_ESCAPE]),
            "space": bool(keys[pygame.K_SPACE]),
>>>>>>> Stashed changes
        }
