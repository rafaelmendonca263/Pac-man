"""Menu principal com labirinto 32x32 centrado sobre fundo preto."""

from typing import Any, Callable, Dict, List, Optional, Tuple

import pygame

import graphics.pygame_to_MLX as mlx

SPEED_CHOICES = (0.7, 1.0, 1.3, 1.5)
MAZE_ATTRS = (
    "maze_matrix",
    "matrix",
    "grid",
    "cells",
    "board",
    "map",
    "tiles",
    "layout",
    "maze",
)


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


def _is_matrix_like(value: Any) -> bool:
    if not isinstance(value, (list, tuple)) or not value:
        return False
    return isinstance(value[0], (list, tuple))


def _extract_matrix_from_obj(obj: Any) -> Optional[Any]:
    if obj is None:
        return None
    if _is_matrix_like(obj):
        return obj

    for attr in MAZE_ATTRS:
        val = getattr(obj, attr, None)
        if _is_matrix_like(val):
            return val
        if (
            val is not None
            and val is not obj
            and not isinstance(val, (int, float, str, bool))
        ):
            nested = _extract_matrix_from_obj(val)
            if nested is not None:
                return nested
    return None


class MainMenu:
    """Menu retro-neon sobreposto ao labirinto centrado sobre fundo preto."""

    def __init__(
        self,
        total_levels: int = 1,
        initial_level: int = 1,
        debug_maze: bool = False,
        speed_multiplier: float = 1.0,
        renderer: Any = None,
        maze: Any = None,
        level_provider: Optional[Callable[[int], Any]] = None,
    ) -> None:
        self.total_levels: int = max(1, total_levels)
        self.start_level: int = max(1, min(initial_level, self.total_levels))
        self.debug_maze: bool = debug_maze
        self.speed_multiplier: float = speed_multiplier
        self.renderer: Any = renderer
        self.maze: Any = maze
        self.level_provider: Optional[Callable[[int], Any]] = level_provider

        self.tile_size: int = getattr(renderer, "tile_size", 32) if renderer else 32
        self.offset_x: int = 0
        self.offset_y: int = getattr(renderer, "hud_height", 58) if renderer else 58

        self._title_font: Optional[pygame.font.Font] = None
        self._item_font: Optional[pygame.font.Font] = None
        self._hint_font: Optional[pygame.font.Font] = None

    def _ensure_fonts(self) -> None:
        if not pygame.font.get_init():
            pygame.font.init()
        if self._title_font is None:
            self._title_font = pygame.font.SysFont("monospace", 42, bold=True)
        if self._item_font is None:
            self._item_font = pygame.font.SysFont("monospace", 22, bold=True)
        if self._hint_font is None:
            self._hint_font = pygame.font.SysFont("monospace", 14)

    def _resolve_maze_matrix(self) -> Any:
        return _extract_matrix_from_obj(self.maze)

    def rebuild_maze_for_level(self, surface: pygame.Surface) -> None:
        """Obtém o labirinto do nível atual e calcula a centragem sem alterar tile_size."""
        if callable(self.level_provider):
            self.maze = self.level_provider(self.start_level - 1)

        if self.renderer is not None and hasattr(self.renderer, "tile_size"):
            self.tile_size = int(getattr(self.renderer, "tile_size", self.tile_size))

        matrix = self._resolve_maze_matrix()
        width, height = surface.get_size()
        hud_h = getattr(self.renderer, "hud_height", 58) if self.renderer else 58

        if isinstance(matrix, (list, tuple)) and matrix:
            rows = len(matrix)
            cols = max(
                (len(r) for r in matrix if isinstance(r, (list, tuple))), default=1
            )
            self.offset_x, self.offset_y = compute_centered_offset(
                cols=cols,
                rows=rows,
                tile_size=self.tile_size,
                win_width=width,
                win_height=height,
                hud_height=hud_h,
                include_hud=False,
            )

    def _draw_maze_backdrop(self, surface: pygame.Surface) -> None:
        width, height = surface.get_size()
        surface.fill((0, 0, 0))

        matrix = self._resolve_maze_matrix()
        if self.renderer is not None and isinstance(matrix, (list, tuple)) and matrix:
            draw_fn = getattr(self.renderer, "draw_maze", None)
            if callable(draw_fn):
                rows = len(matrix)
                cols = max(
                    (len(r) for r in matrix if isinstance(r, (list, tuple))),
                    default=0,
                )
                if rows > 0 and cols > 0:
                    offset_x, offset_y = compute_centered_offset(
                        cols=cols,
                        rows=rows,
                        tile_size=self.tile_size,
                        win_width=width,
                        win_height=height,
                        hud_height=0,
                        include_hud=False,
                    )
                    orig_hud = getattr(self.renderer, "hud_height", 0)
                    try:
                        self.renderer.hud_height = 0
                        maze_surf = pygame.Surface((width, height), pygame.SRCALPHA)
                        draw_fn(matrix, surface=maze_surf, debug=self.debug_maze)
                        surface.blit(maze_surf, (offset_x, offset_y))
                    finally:
                        self.renderer.hud_height = orig_hud

        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(
            surface,
            (45, 115, 255),
            pygame.Rect(14, 14, width - 28, height - 28),
            width=2,
            border_radius=10,
        )

    def _draw_header(
        self, surface: pygame.Surface, title: str, color: Tuple[int, int, int]
    ) -> None:
        self._ensure_fonts()
        assert self._title_font is not None and self._hint_font is not None
        width, _ = surface.get_size()

        title_surf = self._title_font.render(title, True, color)
        surface.blit(title_surf, ((width - title_surf.get_width()) // 2, 54))

        summary = (
            f"Level {self.start_level}/{self.total_levels}  •  "
            f"Speed {self.speed_multiplier:.1f}x  •  "
            f"Debug {'ON' if self.debug_maze else 'OFF'}"
        )
        sub_surf = self._hint_font.render(summary, True, (165, 195, 245))
        surface.blit(sub_surf, ((width - sub_surf.get_width()) // 2, 110))

    def _draw_options(
        self,
        surface: pygame.Surface,
        labels: List[str],
        selected_idx: int,
        start_y: int,
        rects: List[pygame.Rect],
    ) -> None:
        assert self._item_font is not None
        width, _ = surface.get_size()
        rects.clear()

        for idx, label in enumerate(labels):
            active = idx == selected_idx
            color = (255, 225, 65) if active else (225, 235, 250)
            surf = self._item_font.render(
                f"{'▸ ' if active else '  '}{label}", True, color
            )
            x = (width - surf.get_width()) // 2
            y = start_y + idx * 54
            box = pygame.Rect(
                x - 20, y - 6, surf.get_width() + 40, surf.get_height() + 12
            )
            if active:
                pygame.draw.rect(surface, (18, 34, 78, 220), box, border_radius=8)
                pygame.draw.rect(
                    surface, (80, 165, 255), box, width=2, border_radius=8
                )
            surface.blit(surf, (x, y))
            rects.append(box)

    def _draw_footer(self, surface: pygame.Surface, text: str) -> None:
        assert self._hint_font is not None
        width, height = surface.get_size()
        hint = self._hint_font.render(text, True, (140, 165, 210))
        surface.blit(hint, ((width - hint.get_width()) // 2, height - 38))

    def _adjust(self, idx: int, delta: int, surface: pygame.Surface) -> None:
        if idx == 0:
            self.start_level = ((self.start_level - 1 + delta) % self.total_levels) + 1
            self.rebuild_maze_for_level(surface)
        elif idx == 1:
            pos = min(
                range(len(SPEED_CHOICES)),
                key=lambda i: abs(SPEED_CHOICES[i] - self.speed_multiplier),
            )
            self.speed_multiplier = SPEED_CHOICES[(pos + delta) % len(SPEED_CHOICES)]
        elif idx == 2:
            self.debug_maze = not self.debug_maze

    def _activate_main(self, idx: int) -> Optional[str]:
        if idx == 0:
            return "start"
        if idx == 2:
            return "quit"
        return None

    def settings(self) -> Dict[str, Any]:
        return {
            "start_level_index": self.start_level - 1,
            "debug_maze": self.debug_maze,
            "speed_multiplier": self.speed_multiplier,
            "maze": self.maze,
            "tile_size": self.tile_size,
            "offset_x": self.offset_x,
            "offset_y": self.offset_y,
        }

    def run(self, surface: pygame.Surface, fps: int = 60) -> Tuple[str, Dict[str, Any]]:
        """Prepara o labirinto no menu sem iniciar o jogo e devolve ('start', settings) ou ('quit', settings)."""
        clock = pygame.time.Clock()
        in_settings = False
        main_idx = 0
        settings_idx = 0
        rects: List[pygame.Rect] = []

        self.rebuild_maze_for_level(surface)

        while True:
            clock.tick(fps)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit", self.settings()

                if event.type == pygame.KEYDOWN:
                    k = event.key
                    if k == pygame.K_ESCAPE:
                        if in_settings:
                            in_settings = False
                        else:
                            return "quit", self.settings()
                    elif k in (pygame.K_UP, pygame.K_w):
                        if in_settings:
                            settings_idx = (settings_idx - 1) % 4
                        else:
                            main_idx = (main_idx - 1) % 3
                    elif k in (pygame.K_DOWN, pygame.K_s):
                        if in_settings:
                            settings_idx = (settings_idx + 1) % 4
                        else:
                            main_idx = (main_idx + 1) % 3
                    elif (
                        k in (pygame.K_LEFT, pygame.K_a)
                        and in_settings
                        and settings_idx < 3
                    ):
                        self._adjust(settings_idx, -1, surface)
                    elif (
                        k in (pygame.K_RIGHT, pygame.K_d)
                        and in_settings
                        and settings_idx < 3
                    ):
                        self._adjust(settings_idx, 1, surface)
                    elif k in (pygame.K_RETURN, pygame.K_SPACE):
                        if not in_settings:
                            if main_idx == 1:
                                in_settings = True
                                settings_idx = 0
                            else:
                                action = self._activate_main(main_idx)
                                if action:
                                    return action, self.settings()
                        elif settings_idx < 3:
                            self._adjust(settings_idx, 1, surface)
                        else:
                            in_settings = False

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for idx, rect in enumerate(rects):
                        if rect.collidepoint(event.pos):
                            if not in_settings:
                                main_idx = idx
                                if idx == 1:
                                    in_settings = True
                                    settings_idx = 0
                                else:
                                    action = self._activate_main(idx)
                                    if action:
                                        return action, self.settings()
                            else:
                                settings_idx = idx
                                if idx < 3:
                                    self._adjust(idx, 1, surface)
                                else:
                                    in_settings = False
                            break

            self._draw_maze_backdrop(surface)
            if in_settings:
                self._draw_header(surface, "SETTINGS", (110, 215, 255))
                self._draw_options(
                    surface,
                    [
                        f"Start Level : {self.start_level} / {self.total_levels}",
                        f"Speed       : {self.speed_multiplier:.1f}x",
                        f"Maze Debug  : {'ON' if self.debug_maze else 'OFF'}",
                        "Back",
                    ],
                    settings_idx,
                    165,
                    rects,
                )
                self._draw_footer(
                    surface, "Left/Right or Enter to adjust  •  Esc for menu"
                )
            else:
                self._draw_header(surface, "PAC-MAN", (255, 220, 40))
                self._draw_options(
                    surface,
                    ["Start Game", "Settings", "Quit"],
                    main_idx,
                    180,
                    rects,
                )
                self._draw_footer(
                    surface, "Up/Down or Click  •  Enter to select  •  Esc to quit"
                )

            mlx.mlx_sync(fps)
