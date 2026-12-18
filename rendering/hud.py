import pygame
from typing import Any


class HudRenderer:
    """Desenha a barra superior (HUD) com pontuação, vidas, nível e tempo."""

    def __init__(self, height: int = 48, font_size: int = 20) -> None:
        self.height: int = height
        pygame.font.init()
        self.font = pygame.font.SysFont("monospace", font_size, bold=True)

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

        score_surf = self.font.render(f"SCORE {score:06d}", True, (255, 255, 255))
        time_surf = self.font.render(f"TIME {max(0, int(time_left)):02d}s", True, (255, 120, 120))
        hi_surf = self.font.render(f"HI {highscore:06d}", True, (255, 215, 0))
        lv_surf = self.font.render(f"LV {level_num}/{total_levels}", True, (140, 220, 255))

        half_h = self.height // 2
        y_top = max(2, (half_h - score_surf.get_height()) // 2)
        y_bot = half_h + max(2, (half_h - lv_surf.get_height()) // 2)

        # Linha 1 (em cima): SCORE à esquerda, TIME ao centro, HI à direita
        surface.blit(score_surf, (pad, y_top))
        surface.blit(time_surf, ((width - time_surf.get_width()) // 2, y_top))
        surface.blit(hi_surf, (width - hi_surf.get_width() - pad, y_top))

        # Linha 2 (em baixo): LV à esquerda, LIVES à direita
        surface.blit(lv_surf, (pad, y_bot))

        if life_icon is not None:
            icon_size = max(16, min(22, half_h - 6))
            icon = pygame.transform.scale(life_icon, (icon_size, icon_size))
            icon_y = half_h + max(2, (half_h - icon.get_height()) // 2)
            for i in range(max(0, lives)):
                x_icon = width - pad - (i + 1) * (icon_size + 4) + 4
                surface.blit(icon, (x_icon, icon_y))
        else:
            lives_surf = self.font.render(f"LIVES {max(0, lives)}", True, (255, 255, 0))
            surface.blit(lives_surf, (width - lives_surf.get_width() - pad, y_bot))
