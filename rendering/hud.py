from typing import Any

import pygame


class HudRenderer:
    """Desenha a barra superior (HUD) com pontuação, vidas, nível e tempo."""

    def __init__(self, height: int = 58, font_size: int = 20) -> None:
        self.height: int = height
        if not pygame.font.get_init():
            pygame.font.init()
        self.font = pygame.font.SysFont("monospace", font_size, bold=True)
        self._cached_icon_source: Any | None = None
        self._cached_icon_size: int = 0
        self._cached_icon: pygame.Surface | None = None

    def _get_life_icon(self, life_icon: Any, icon_size: int) -> pygame.Surface | None:
        if life_icon is None or icon_size <= 0:
            return None
        if (
            self._cached_icon is None
            or self._cached_icon_source is not life_icon
            or self._cached_icon_size != icon_size
        ):
            self._cached_icon_source = life_icon
            self._cached_icon_size = icon_size
            self._cached_icon = pygame.transform.scale(life_icon, (icon_size, icon_size))
        return self._cached_icon

    def draw(
        self,
        surface: pygame.Surface,
        score: int,
        highscore: int,
        lives: int,
        level_num: int,
        total_levels: int,
        time_left: float,
        life_icon: Any | None = None,
    ) -> None:
        width = surface.get_width()
        pad = 12

        # Fundo da barra superior + linha divisória
        pygame.draw.rect(surface, (15, 15, 30), (0, 0, width, self.height))
        pygame.draw.line(
            surface, (60, 80, 180), (0, self.height - 1), (width, self.height - 1), 2
        )

        score_surf = self.font.render(f"SCORE {max(0, score):06d}", True, (255, 255, 255))
        time_surf = self.font.render(
            f"TIME {max(0, int(time_left)):02d}s", True, (255, 120, 120)
        )
        hi_surf = self.font.render(f"HI {max(0, highscore):06d}", True, (255, 215, 0))
        lv_surf = self.font.render(
            f"LV {max(0, level_num)}/{max(1, total_levels)}", True, (140, 220, 255)
        )

        half_h = self.height // 2
        y_top = max(2, (half_h - score_surf.get_height()) // 2)
        y_bot = half_h + max(2, (half_h - lv_surf.get_height()) // 2)

        # Linha 1: SCORE à esquerda, TIME ao centro, HI à direita
        surface.blit(score_surf, (pad, y_top))
        time_x = max(pad + score_surf.get_width() + 8, (width - time_surf.get_width()) // 2)
        surface.blit(time_surf, (time_x, y_top))
        surface.blit(hi_surf, (max(pad, width - hi_surf.get_width() - pad), y_top))

        # Linha 2: LV à esquerda, vidas à direita
        surface.blit(lv_surf, (pad, y_bot))

        icon_size = max(14, min(22, half_h - 6))
        scaled_icon = self._get_life_icon(life_icon, icon_size)
        safe_lives = max(0, lives)

        if scaled_icon is not None:
            icon_y = half_h + max(2, (half_h - scaled_icon.get_height()) // 2)
            for i in range(safe_lives):
                x_icon = width - pad - (i + 1) * (icon_size + 4) + 4
                surface.blit(scaled_icon, (x_icon, icon_y))
        else:
            lives_surf = self.font.render(f"LIVES {safe_lives}", True, (255, 255, 0))
            surface.blit(
                lives_surf, (max(pad, width - lives_surf.get_width() - pad), y_bot)
            )
