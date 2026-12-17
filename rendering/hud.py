from typing import Any
import pygame


class HudRenderer:
    """Desenha a barra superior (HUD) à largura total do ecrã em fullscreen."""

    def __init__(self, height: int = 58, font_size: int = 20) -> None:
        """Inicializa a altura do HUD e o tipo de letra."""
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
        """Desenha pontuação, tempo, recorde, nível e vidas na barra superior."""
        width = surface.get_width()
        pad = 16

        # Fundo da barra superior a toda a largura + linha divisória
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
            f"LV {max(1, level_num)}/{max(1, total_levels)}", True, (140, 220, 255)
        )

        half_h = self.height // 2
        y_top = max(2, (half_h - score_surf.get_height()) // 2)
        y_bot = half_h + max(2, (half_h - lv_surf.get_height()) // 2)

        # Linha 1: SCORE à esquerda, TIME ao centro, HI à direita
        score_x = pad
        time_x = max(score_x + score_surf.get_width() + pad, (width - time_surf.get_width()) // 2)
        hi_x = max(time_x + time_surf.get_width() + pad, width - hi_surf.get_width() - pad)

        surface.blit(score_surf, (score_x, y_top))
        surface.blit(time_surf, (time_x, y_top))
        surface.blit(hi_surf, (hi_x, y_top))

        # Linha 2: LV à esquerda, ícones de vida (ou texto LIVES) à direita
        lv_x = pad
        surface.blit(lv_surf, (lv_x, y_bot))

        right_limit = width - pad
        left_limit = lv_x + lv_surf.get_width() + pad
        available_w = max(0, right_limit - left_limit)

        safe_lives = max(0, lives)
        if life_icon is not None and available_w > 0:
            icon_size = max(14, min(24, half_h - 6))
            step = icon_size + 6
            max_icons = min(safe_lives, available_w // step)

            icon = pygame.transform.scale(life_icon, (icon_size, icon_size))
            icon_y = half_h + max(2, (half_h - icon.get_height()) // 2)

            for i in range(max_icons):
                x_icon = right_limit - (i + 1) * step + 6
                surface.blit(icon, (x_icon, icon_y))

            # Se houver mais vidas do que ícones que caibam na linha, mostra "+N"
            extra = safe_lives - max_icons
            if extra > 0:
                extra_surf = self.font.render(f"+{extra}", True, (255, 255, 0))
                extra_x = max(left_limit, right_limit - max_icons * step - extra_surf.get_width() - 6)
                surface.blit(extra_surf, (extra_x, y_bot))
        else:
            lives_surf = self.font.render(f"LIVES {safe_lives}", True, (255, 255, 0))
            lives_x = max(left_limit, right_limit - lives_surf.get_width())
            surface.blit(lives_surf, (lives_x, y_bot))
