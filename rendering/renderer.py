"""Módulo de renderização responsável por traduzir o estado do jogo em chamadas gráficas da MLX."""

import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import pygame

import graphics.pygame_to_MLX as mlx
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

    def _entity_xy_pixels(
        self, raw: Any, maze_matrix: Any = None
    ) -> Tuple[int, int]:
        """Converte uma entidade com position=(row, col) ou x/y para (px, py)."""
        pos = getattr(raw, "position", None)
        if isinstance(pos, (tuple, list)) and len(pos) >= 2:
            row_val, col_val = pos[0], pos[1]
        else:
            row_val = getattr(raw, "row", getattr(raw, "y", 0))
            col_val = getattr(raw, "col", getattr(raw, "x", 0))

        r = int(row_val or 0)
        c = int(col_val or 0)

        rows = len(maze_matrix) if maze_matrix else 0
        cols = len(maze_matrix[0]) if rows > 0 else 0
        if rows > 0 and cols > 0 and r < rows and c < cols:
            return c * self.tile_size, r * self.tile_size
        return c, r

    def _normalize_pacman(
        self, raw: Any, maze_matrix: Any = None
    ) -> Optional[Tuple[int, int, str, int]]:
        """Normaliza o Pac-Man para (px, py, direction, frame)."""
        if raw is None:
            return None
        if isinstance(raw, (tuple, list)) and len(raw) >= 2:
            px = int(raw[0])
            py = int(raw[1])
            direction = str(raw[2]) if len(raw) > 2 and raw[2] else "right"
            frame = int(raw[3]) if len(raw) > 3 and raw[3] is not None else 0
            return px, py, direction, frame

        px, py = self._entity_xy_pixels(raw, maze_matrix)
        direction = (
            getattr(raw, "direction", getattr(raw, "dir", "right")) or "right"
        )
        frame = getattr(raw, "frame", 0)
        return px, py, str(direction), int(frame or 0)

    def _normalize_ghosts(
        self, raw_ghosts: Any, maze_matrix: Any = None
    ) -> List[Tuple[str, int, int]]:
        """Normaliza a coleção de fantasmas para [(name, px, py), ...]."""
        result: List[Tuple[str, int, int]] = []
        if not raw_ghosts:
            return result

        iterable = (
            raw_ghosts.values()
            if isinstance(raw_ghosts, dict)
            else raw_ghosts
        )
        for ghost in iterable:
            if ghost is None:
                continue
            if isinstance(ghost, (tuple, list)) and len(ghost) >= 3:
                result.append((str(ghost[0]), int(ghost[1]), int(ghost[2])))
                continue

            mode = getattr(ghost, "_mode", None)
            mode_val = getattr(mode, "value", mode)
            if mode_val == "frightened":
                name = "scared"
            else:
                name = (
                    getattr(ghost, "name", None)
                    or type(ghost).__name__.lower()
                )

            px, py = self._entity_xy_pixels(ghost, maze_matrix)
            result.append((str(name), px, py))
        return result

    def _normalize_items(
        self, raw_items: Any, maze_matrix: Any = None
    ) -> List[Tuple[str, int, int]]:
        """Normaliza os itens para [(name, px, py), ...]."""
        result: List[Tuple[str, int, int]] = []
        if not raw_items:
            return result

        iterable = (
            raw_items.values() if isinstance(raw_items, dict) else raw_items
        )
        for item in iterable:
            if item is None:
                continue
            if isinstance(item, (tuple, list)) and len(item) >= 3:
                result.append((str(item[0]), int(item[1]), int(item[2])))
                continue

            name = (
                getattr(
                    item,
                    "name",
                    getattr(item, "kind", getattr(item, "item_type", "dot")),
                )
                or "dot"
            )
            px, py = self._entity_xy_pixels(item, maze_matrix)
            result.append((str(name), px, py))
        return result

    def _extract_entities(
        self,
        entities: Any,
        maze_matrix: Any = None,
    ) -> Tuple[
        Optional[Tuple[int, int, str, int]],
        List[Tuple[str, int, int]],
        List[Tuple[str, int, int]],
    ]:
        """Extrai pacman, ghosts e items de um dict ou objeto sem usar fallback."""
        if entities is None:
            return None, [], []

        if isinstance(entities, dict):
            raw_pacman = entities.get("pacman")
            raw_ghosts = entities.get("ghosts") or []
            raw_items = entities.get("items") or []
        else:
            raw_pacman = getattr(entities, "pacman", None)
            raw_ghosts = getattr(entities, "ghosts", None) or []
            raw_items = getattr(entities, "items", None) or []

        pacman = (
            self._normalize_pacman(raw_pacman, maze_matrix)
            if raw_pacman is not None
            else None
        )
        ghosts = self._normalize_ghosts(raw_ghosts, maze_matrix)
        items = self._normalize_items(raw_items, maze_matrix)
        return pacman, ghosts, items

    def _compute_offsets(
        self, maze_matrix: Any, target_surface: Any
    ) -> Tuple[int, int]:
        """Calcula offsets de centragem do labirinto dentro da janela."""
        rows = len(maze_matrix)
        cols = len(maze_matrix[0]) if rows > 0 else 0
        maze_w = cols * self.tile_size
        maze_h = rows * self.tile_size
        win_w, win_h = target_surface.get_size()

        offset_x = (win_w - maze_w) // 2 if win_w > maze_w else 0
        usable_h = max(0, win_h - self.hud_height)
        offset_y = (
            self.hud_height + (usable_h - maze_h) // 2
            if usable_h > maze_h
            else 0
        )
        return offset_x, offset_y

    def render_frame(self, maze_matrix: Any, entities: Any = None) -> None:
        """Desenha o labirinto e entidades no surface ativo sem gerir clear/sync."""
        target_surface = pygame.display.get_surface()
        if target_surface is None or not maze_matrix:
            return

        pacman, ghosts, items = self._extract_entities(entities, maze_matrix)
        offset_x, offset_y = self._compute_offsets(maze_matrix, target_surface)

        self.draw_maze(
            maze_matrix,
            offset_x=offset_x,
            offset_y=offset_y,
            surface=target_surface,
        )

        for item_name, px, py in items:
            self.draw_item(
                item_name,
                px,
                py,
                offset_x=offset_x,
                offset_y=offset_y,
                surface=target_surface,
            )

        for ghost_name, px, py in ghosts:
            self.draw_ghost(
                ghost_name,
                px,
                py,
                offset_x=offset_x,
                offset_y=offset_y,
                surface=target_surface,
            )

        if pacman is not None:
            pac_x, pac_y, pac_dir, pac_frame = pacman
            self.draw_pacman(
                pac_x,
                pac_y,
                direction=pac_dir,
                frame=pac_frame,
                offset_x=offset_x,
                offset_y=offset_y,
            )

    def render_frame_update(
        self,
        maze_matrix: Any,
        entities: Any = None,
        fps: int = 60,
    ) -> None:
        """Limpa a janela, desenha a cena completa e sincroniza o frame."""
        target_surface = pygame.display.get_surface()
        if target_surface is None or not maze_matrix:
            return

        mlx.mlx_clear_window()
        self.render_frame(maze_matrix, entities)
        mlx.mlx_sync(fps)
