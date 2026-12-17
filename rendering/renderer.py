"""Módulo de renderização responsável por traduzir o estado do jogo em chamadas gráficas da MLX."""

import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import pygame

from graphics.pygame_to_MLX import (
    mlx_load_image_from_file,
    mlx_put_image_to_window,
)


@dataclass
class RenderState:
    """Estado agrupado para renderização do frame."""

    maze_matrix: Any
    items: List[Tuple[str, int, int]]
    ghosts: List[Tuple[str, int, int]]
    pacman: Tuple[int, int, str, int]
    hud_state: Dict[str, Any]
    overlay_state: Optional[str] = None
    debug_maze: bool = False


class GameRenderer:
    """Gere o desenho do labirinto, pac-man, itens, fantasmas e overlays."""

    def __init__(self, tile_size: int = 32, hud_height: int = 58) -> None:
        """Inicializa os parâmetros e dicionários de sprites do renderer."""
        self.tile_size: int = tile_size
        self.hud_height: int = hud_height
        self.wall_tiles: Dict[int, Any] = {}
        self.pacman_frames: Dict[str, list] = {}
        self.ghosts: Dict[str, Any] = {}
        self.items: Dict[str, Any] = {}
        self.wall_color: Tuple[int, int, int] = (33, 66, 222)
        self.wall_thickness: int = 4

    def load_assets(self) -> None:
        """Carrega os sprites disponíveis a partir da pasta assets."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        directions = ["up", "down", "left", "right"]
        for direction in directions:
            self.pacman_frames[direction] = []
            for i in range(1, 4):
                path = os.path.join(
                    base_dir, "assets", f"pacman-{direction}", f"{i}.png"
                )
                if os.path.exists(path):
                    img = mlx_load_image_from_file(path)
                    if img:
                        self.pacman_frames[direction].append(img)

        ghost_names = ["blinky", "pinky", "inky", "clyde", "blue_ghost"]
        for name in ghost_names:
            path = os.path.join(base_dir, "assets", "ghosts", f"{name}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.ghosts[name] = img

        other_items = ["dot", "strawberry", "apple", "cherry", "berry"]
        for item in other_items:
            path = os.path.join(base_dir, "assets", "other", f"{item}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.items[item] = img

    def _image_size(self, img: Any) -> Optional[Tuple[int, int]]:
        """Devolve (largura, altura) se for possível obter do objeto de imagem."""
        if img is None:
            return None
        if hasattr(img, "get_width") and hasattr(img, "get_height"):
            return int(img.get_width()), int(img.get_height())
        if isinstance(img, dict):
            w = img.get("width") or img.get("w")
            h = img.get("height") or img.get("h")
            if isinstance(w, int) and isinstance(h, int):
                return w, h
            surf = img.get("surface") or img.get("image")
            if (
                surf is not None
                and hasattr(surf, "get_width")
                and hasattr(surf, "get_height")
            ):
                return int(surf.get_width()), int(surf.get_height())
        return None

    def _draw_cell_walls(
        self,
        target: Any,
        wall_value: int,
        x: int,
        y: int,
    ) -> None:
        """Desenha manualmente as paredes de uma célula conforme os bits ativos."""
        if target is None or not isinstance(target, pygame.Surface):
            return

        t = max(2, min(self.wall_thickness, self.tile_size // 2))
        s = self.tile_size

        # Convenção de bits: 1=Norte/Cima, 2=Direita, 4=Baixo, 8=Esquerda
        if wall_value & 1:
            pygame.draw.rect(target, self.wall_color, (x, y, s, t))
        if wall_value & 2:
            pygame.draw.rect(target, self.wall_color, (x + s - t, y, t, s))
        if wall_value & 4:
            pygame.draw.rect(target, self.wall_color, (x, y + s - t, s, t))
        if wall_value & 8:
            pygame.draw.rect(target, self.wall_color, (x, y, t, s))

    def draw_maze(
        self,
        maze_matrix: Any,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
        debug: bool = False,
        surface: Any = None,
    ) -> None:
        """Desenha o labirinto manualmente suportando matrizes de int ou de Maze.Cell."""
        if not maze_matrix:
            return

        target = surface if surface is not None else pygame.display.get_surface()
        base_y = self.hud_height if offset_y is None else offset_y

        for row_idx, row in enumerate(maze_matrix):
            for col_idx, cell in enumerate(row):
                wall_value = getattr(cell, "walls", cell)
                if not isinstance(wall_value, int) or wall_value <= 0:
                    continue

                x = offset_x + col_idx * self.tile_size
                y = base_y + row_idx * self.tile_size
                if debug:
                    print(f"Cell walls: {wall_value} at ({row_idx}, {col_idx})")
                self._draw_cell_walls(target, wall_value, x, y)

    def draw_item(
        self,
        item_name: str,
        pixel_x: int,
        pixel_y: int,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
        surface: Any = None,
    ) -> None:
        """Desenha um item (bolinha de pontos ou berry) centrado na célula."""
        base_y = self.hud_height if offset_y is None else offset_y
        x = offset_x + pixel_x
        y = base_y + pixel_y
        key = (item_name or "").lower()

        cx = x + self.tile_size // 2
        cy = y + self.tile_size // 2

        item_img = self.items.get(key) or self.items.get(item_name)
        if item_img:
            size = self._image_size(item_img)
            if size is not None:
                w, h = size
                draw_x = cx - w // 2
                draw_y = cy - h // 2
            else:
                draw_x = x
                draw_y = y
            mlx_put_image_to_window(item_img, draw_x, draw_y)
            return

        target = surface if surface is not None else pygame.display.get_surface()
        if not isinstance(target, pygame.Surface):
            return

        if key == "dot":
            pygame.draw.circle(
                target, (255, 220, 140), (cx, cy), max(3, self.tile_size // 7)
            )
        else:
            color = (
                (255, 50, 90)
                if "straw" in key or "berry" in key
                else (255, 110, 40)
            )
            pygame.draw.circle(
                target, color, (cx, cy), max(6, self.tile_size // 4)
            )

    def draw_pacman(
        self,
        pixel_x: int,
        pixel_y: int,
        direction: str = "right",
        frame: int = 0,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
    ) -> None:
        """Desenha o Pac-Man na posição centrada do labirinto."""
        base_y = self.hud_height if offset_y is None else offset_y
        frames = self.pacman_frames.get(direction, [])
        if frames:
            current_frame = frames[frame % len(frames)]
            mlx_put_image_to_window(
                current_frame, offset_x + pixel_x, base_y + pixel_y
            )

    def draw_ghost(
        self,
        ghost_name: str,
        pixel_x: int,
        pixel_y: int,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
        surface: Any = None,
    ) -> None:
        """Desenha um fantasma na posição relativa ao labirinto."""
        base_y = self.hud_height if offset_y is None else offset_y
        x = offset_x + pixel_x
        y = base_y + pixel_y
        key = (ghost_name or "").lower()

        ghost_img = self.ghosts.get(key) or self.ghosts.get(ghost_name)
        if ghost_img:
            mlx_put_image_to_window(ghost_img, x, y)
            return

        target = surface if surface is not None else pygame.display.get_surface()
        if not isinstance(target, pygame.Surface):
            return

        palette = {
            "blinky": (255, 50, 50),
            "pinky": (255, 140, 200),
            "inky": (60, 220, 255),
            "clyde": (255, 165, 50),
            "blue_ghost": (50, 90, 255),
            "scared": (50, 90, 255),
        }
        color = palette.get(key, (220, 80, 220))
        pad = max(3, self.tile_size // 8)
        rect = pygame.Rect(
            x + pad,
            y + pad,
            self.tile_size - 2 * pad,
            self.tile_size - 2 * pad,
        )
        pygame.draw.rect(
            target, color, rect, border_radius=max(4, self.tile_size // 4)
        )

    def _free_cells(
        self, maze_matrix: Any, pac_x: int, pac_y: int
    ) -> List[Tuple[int, int]]:
        """Devolve coordenadas em píxeis de células livres do labirinto."""
        if not maze_matrix:
            return []

        pac_col = pac_x // max(1, self.tile_size)
        pac_row = pac_y // max(1, self.tile_size)
        cells: List[Tuple[int, int]] = []

        for r_idx, row in enumerate(maze_matrix):
            for c_idx, cell in enumerate(row):
                if c_idx == pac_col and r_idx == pac_row:
                    continue
                val = getattr(cell, "walls", cell)
                if isinstance(val, int) and val < 15:
                    cells.append((c_idx * self.tile_size, r_idx * self.tile_size))
        return cells

    def _fallback_pacman(
        self, maze_matrix: Any, pacman: Tuple[int, int, str, int]
    ) -> Tuple[int, int, str, int]:
        """Garante uma posição válida no Pac-Man se vier em (0, 0) numa célula fechada."""
        pac_x, pac_y, pac_dir, pac_frame = pacman
        if not maze_matrix or (pac_x != 0 or pac_y != 0):
            return pacman

        first_cell = maze_matrix[0][0] if maze_matrix and maze_matrix[0] else None
        val = getattr(first_cell, "walls", first_cell)
        if isinstance(val, int) and val < 15:
            return pacman

        for r_idx, row in enumerate(maze_matrix):
            for c_idx, cell in enumerate(row):
                c_val = getattr(cell, "walls", cell)
                if isinstance(c_val, int) and c_val < 15:
                    return (
                        c_idx * self.tile_size,
                        r_idx * self.tile_size,
                        pac_dir,
                        pac_frame,
                    )
        return pacman

    def _fallback_ghosts(
        self, maze_matrix: Any, pac_x: int, pac_y: int
    ) -> List[Tuple[str, int, int]]:
        """Gera posições de teste para fantasmas em células livres quando ghosts vier vazio."""
        candidates = list(reversed(self._free_cells(maze_matrix, pac_x, pac_y)))
        if not candidates:
            return []

        names = ["blinky", "pinky", "inky", "clyde"]
        step = max(1, len(candidates) // len(names))
        result: List[Tuple[str, int, int]] = []
        for idx, name in enumerate(names):
            px, py = candidates[min(idx * step, len(candidates) - 1)]
            result.append((name, px, py))
        return result

    def _fallback_items(
        self,
        maze_matrix: Any,
        existing_items: List[Tuple[str, int, int]],
        pac_x: int,
        pac_y: int,
    ) -> List[Tuple[str, int, int]]:
        """Preenche bolinhas e berries de teste quando items vier vazio ou sem berries."""
        if not maze_matrix:
            return existing_items

        updated = list(existing_items)
        occupied = {(px, py) for _, px, py in updated}
        free = [
            (px, py)
            for px, py in self._free_cells(maze_matrix, pac_x, pac_y)
            if (px, py) not in occupied
        ]

        if not updated:
            for px, py in free:
                updated.append(("dot", px, py))
                occupied.add((px, py))

        has_berry = any(
            (name or "").lower() in ("strawberry", "apple", "cherry", "berry")
            or "berry" in (name or "").lower()
            or "straw" in (name or "").lower()
            for name, _, _ in updated
        )
        if not has_berry and free:
            berry_names = ["strawberry", "apple"]
            step = max(1, len(free) // len(berry_names))
            for idx, b_name in enumerate(berry_names):
                bx, by = free[min(idx * step, len(free) - 1)]
                updated.append((b_name, bx, by))

        return updated

    def _draw_overlay(self, target: Any, overlay_state: str) -> None:
        """Desenha a caixa de estado (victory, game_over, paused) no ecrã."""
        if target is None or not isinstance(target, pygame.Surface):
            return

        if not pygame.font.get_init():
            pygame.font.init()

        font = pygame.font.SysFont(None, 36)
        if overlay_state == "victory":
            msg = "NIVEL COMPLETO - ENTER / ESPACO"
            color = (80, 255, 120)
        elif overlay_state == "game_over":
            msg = "GAME OVER - R PARA REINICIAR"
            color = (255, 80, 80)
        elif overlay_state == "paused":
            msg = "PAUSA - P PARA CONTINUAR"
            color = (255, 220, 80)
        else:
            return

        text_surf = font.render(msg, True, color)
        rect = text_surf.get_rect(
            center=(target.get_width() // 2, target.get_height() // 2)
        )
        box_rect = rect.inflate(28, 18)

        pygame.draw.rect(target, (15, 15, 25), box_rect)
        pygame.draw.rect(target, color, box_rect, width=2)
        target.blit(text_surf, rect)

    def render_frame(
        self,
        surface: Any = None,
        hud: Any = None,
        state: Optional[RenderState] = None,
        offset_x: int = 0,
        offset_y: Optional[int] = None,
        *,
        maze_matrix: Any = None,
        items: Optional[List[Tuple[str, int, int]]] = None,
        ghosts: Optional[List[Tuple[str, int, int]]] = None,
        pacman: Optional[Tuple[int, int, str, int]] = None,
        hud_state: Optional[Dict[str, Any]] = None,
        overlay_state: Optional[str] = None,
        debug_maze: bool = False,
    ) -> None:
        """Desenha um frame completo compatível com RenderState ou argumentos diretos."""
        target_surface = (
            surface if surface is not None else pygame.display.get_surface()
        )

        resolved_maze = state.maze_matrix if state is not None else maze_matrix
        resolved_items = state.items if state is not None else (items or [])
        resolved_ghosts = state.ghosts if state is not None else (ghosts or [])
        resolved_pacman = (
            state.pacman
            if state is not None
            else (pacman if pacman is not None else (0, 0, "right", 0))
        )
        resolved_hud_state = (
            state.hud_state if state is not None else (hud_state or {})
        )
        resolved_overlay = (
            state.overlay_state if state is not None else overlay_state
        )
        resolved_debug = (
            state.debug_maze if state is not None else debug_maze
        )

        if resolved_maze is not None:
            resolved_pacman = self._fallback_pacman(
                resolved_maze, resolved_pacman
            )

        pac_x, pac_y, pac_dir, pac_frame = resolved_pacman

        if not resolved_ghosts and resolved_maze is not None:
            resolved_ghosts = self._fallback_ghosts(
                resolved_maze, pac_x, pac_y
            )

        if resolved_maze is not None:
            resolved_items = self._fallback_items(
                resolved_maze, resolved_items, pac_x, pac_y
            )

        if (
            offset_x == 0
            and offset_y is None
            and target_surface is not None
            and resolved_maze
        ):
            rows = len(resolved_maze)
            cols = len(resolved_maze[0]) if rows > 0 else 0
            maze_w = cols * self.tile_size
            maze_h = rows * self.tile_size
            win_w, win_h = target_surface.get_size()
            if win_w > maze_w:
                offset_x = (win_w - maze_w) // 2
            usable_h = max(0, win_h - self.hud_height)
            if usable_h > maze_h:
                offset_y = self.hud_height + (usable_h - maze_h) // 2

        if resolved_maze is not None:
            self.draw_maze(
                resolved_maze,
                offset_x=offset_x,
                offset_y=offset_y,
                debug=resolved_debug,
                surface=target_surface,
            )

        for item_name, px, py in resolved_items:
            self.draw_item(
                item_name,
                px,
                py,
                offset_x=offset_x,
                offset_y=offset_y,
                surface=target_surface,
            )

        for ghost_name, px, py in resolved_ghosts:
            self.draw_ghost(
                ghost_name,
                px,
                py,
                offset_x=offset_x,
                offset_y=offset_y,
                surface=target_surface,
            )

        self.draw_pacman(
            pac_x,
            pac_y,
            direction=pac_dir,
            frame=pac_frame,
            offset_x=offset_x,
            offset_y=offset_y,
        )

        if resolved_overlay:
            self._draw_overlay(target_surface, resolved_overlay)

        life_icon = (
            self.pacman_frames["right"][0]
            if self.pacman_frames.get("right")
            else None
        )
        if hud is not None:
            hud.draw(
                surface=target_surface,
                score=resolved_hud_state.get("score", 0),
                highscore=resolved_hud_state.get("highscore", 0),
                lives=resolved_hud_state.get("lives", 3),
                level_num=resolved_hud_state.get("level_num", 1),
                total_levels=resolved_hud_state.get("total_levels", 1),
                time_left=resolved_hud_state.get("time_left", 0),
                life_icon=life_icon,
            )
