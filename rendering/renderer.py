"""Módulo de renderização responsável por traduzir o estado do jogo em chamadas gráficas da MLX."""

import os
import pygame
<<<<<<< HEAD

import graphics.pygame_to_MLX as mlx
=======
from typing import Dict, Any, List, Tuple, Optional
>>>>>>> Miguel/logic
from graphics.pygame_to_MLX import (
    mlx_put_image_to_window,
    mlx_load_image_from_file,
)


class GameRenderer:
    """Gere o desenho do labirinto, pac-man e fantasmas na janela com assets individuais (32x32)."""

    def __init__(self, tile_size: int = 32, hud_height: int = 58) -> None:
        self.tile_size: int = tile_size
        self.hud_height: int = hud_height
        self.wall_tiles: Dict[int, Any] = {}
        self.pacman_frames: Dict[str, list] = {}
        self.ghosts: Dict[str, Any] = {}
        self.items: Dict[str, Any] = {}
        self._title_font: Optional[pygame.font.Font] = None
        self._info_font: Optional[pygame.font.Font] = None

    def load_assets(self) -> None:
        """Carrega os sprites individuais e redimensiona-os automaticamente para o tile_size."""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # 1. Carregar as paredes (sprite_0 a sprite_8)
        for i in range(9):
            path = os.path.join(base_dir, "assets", "wall", f"sprite_{i}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.wall_tiles[i] = pygame.transform.scale(img, (self.tile_size, self.tile_size))
            else:
                print(f"Aviso: Não encontrou o sprite da parede em {path}")

        # 2. Carregar o Pac-Man por direções e frames
        directions = ['up', 'down', 'left', 'right']
        for direction in directions:
            self.pacman_frames[direction] = []
            for i in range(1, 4):
                path = os.path.join(base_dir, "assets", f"pacman-{direction}", f"{i}.png")
                if os.path.exists(path):
                    img = mlx_load_image_from_file(path)
                    if img:
                        scaled_img = pygame.transform.scale(img, (self.tile_size, self.tile_size))
                        self.pacman_frames[direction].append(scaled_img)

        # 3. Carregar os fantasmas
        ghost_names = ['blinky', 'pinky', 'inky', 'clyde', 'blue_ghost']
        for name in ghost_names:
            path = os.path.join(base_dir, "assets", "ghosts", f"{name}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.ghosts[name] = pygame.transform.scale(img, (self.tile_size, self.tile_size))

        # 4. Carregar os outros itens
        other_items = ['dot', 'strawberry', 'apple']
        for item in other_items:
            path = os.path.join(base_dir, "assets", "other", f"{item}.png")
            if os.path.exists(path):
                img = mlx_load_image_from_file(path)
                if img:
                    self.items[item] = pygame.transform.scale(img, (self.tile_size, self.tile_size))

    def get_wall_sprite_index(self, cell_value: int, row_idx: int, col_idx: int) -> int:
        """Seleciona o índice de sprite (0 a 8) para cada valor/bitmask da célula."""
        if cell_value <= 0:
            return 0

<<<<<<< HEAD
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
=======
        match cell_value:
            case 15:
                return 8  # bloco / padrão completo
            case 1 | 2 | 4 | 8:
                return 2  # 1 bit ativo
            case 3 | 6 | 9 | 12:
                return 4  # 2 bits ativos (cantos)
            case 5 | 10:
                return 1  # 2 bits opostos (linhas)
            case 7 | 11 | 13 | 14:
                return 8  # 3 bits ativos (junção)
            case _:
                return 0
>>>>>>> Miguel/logic

    def draw_maze(self, maze_matrix, debug: bool = False) -> None:
        """Percorre a matriz de inteiros e desenha o sprite de parede correto."""
        for row_idx, row in enumerate(maze_matrix):
            for col_idx, cell in enumerate(row):
                x = col_idx * self.tile_size
                y = self.hud_height + row_idx * self.tile_size
                if cell > 0:
                    sprite_idx = self.get_wall_sprite_index(cell, row_idx, col_idx)
                    wall_img = self.wall_tiles.get(sprite_idx, self.wall_tiles.get(0))
                    if debug:
                        print(f"Cell value: {cell} -> Sprite Index: {sprite_idx}")
                    if wall_img:
                        mlx_put_image_to_window(wall_img, x, y)

    def draw_item(self, item_name: str, pixel_x: int, pixel_y: int) -> None:
        """Desenha um item ('dot', 'strawberry', 'apple') na posição em píxeis."""
        item_img = self.items.get(item_name)
        if item_img:
            mlx_put_image_to_window(item_img, pixel_x, pixel_y + self.hud_height)

    def draw_pacman(self, pixel_x: int, pixel_y: int, direction: str = 'right', frame: int = 0) -> None:
        """Desenha o Pac-Man tendo em conta a direção para carregar a pasta certa."""
        frames = self.pacman_frames.get(direction, [])
        if frames:
            current_frame = frames[frame % len(frames)]
            mlx_put_image_to_window(current_frame, pixel_x, pixel_y + self.hud_height)

<<<<<<< HEAD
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
=======
    def draw_ghost(self, ghost_name: str, pixel_x: int, pixel_y: int) -> None:
        """Desenha um fantasma específico na posição de píxeis atual."""
        if ghost_name in self.ghosts:
            mlx_put_image_to_window(self.ghosts[ghost_name], pixel_x, pixel_y + self.hud_height)

    def _ensure_fonts(self) -> None:
        """Inicializa e guarda em cache as fontes dos overlays."""
        if not pygame.font.get_init():
            pygame.font.init()
        if self._title_font is None:
            self._title_font = pygame.font.SysFont("monospace", 28, bold=True)
        if self._info_font is None:
            self._info_font = pygame.font.SysFont("monospace", 16, bold=True)

    def draw_overlay(self, surface: pygame.Surface, state: str, score: int = 0) -> None:
        """Desenha um overlay simples para 'paused', 'victory' ou 'game_over'."""
        self._ensure_fonts()
        width, height = surface.get_size()

        dim = pygame.Surface((width, height), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 175))
        surface.blit(dim, (0, 0))

        configs = {
            "paused": ("PAUSED", (140, 220, 255), "Press P to resume"),
            "victory": ("YOU WIN!", (120, 255, 150), f"SCORE {score:06d}  |  Press R to restart"),
            "game_over": ("GAME OVER", (255, 90, 90), f"SCORE {score:06d}  |  Press R to retry"),
        }
        title_str, title_color, sub_str = configs.get(
            state, ("PAUSED", (255, 255, 255), "")
        )

        title_surf = self._title_font.render(title_str, True, title_color)
        sub_surf = self._info_font.render(sub_str, True, (240, 240, 240))

        play_center_y = self.hud_height + (height - self.hud_height) // 2
        surface.blit(
            title_surf,
            ((width - title_surf.get_width()) // 2, play_center_y - 34),
        )
        if sub_str:
            surface.blit(
                sub_surf,
                ((width - sub_surf.get_width()) // 2, play_center_y + 8),
            )

    def render_frame(
        self,
        surface: pygame.Surface,
        hud: Any,
        maze_matrix,
        items: List[Tuple[str, int, int]],
        ghosts: List[Tuple[str, int, int]],
        pacman: Tuple[int, int, str, int],
        hud_state: Dict[str, Any],
        overlay_state: Optional[str] = None,
        debug_maze: bool = False,
    ) -> None:
        """Desenha um frame completo respeitando a ordem visual e o offset da HUD."""
        self.draw_maze(maze_matrix, debug=debug_maze)

        for item_name, px, py in items:
            self.draw_item(item_name, px, py)

        for ghost_name, px, py in ghosts:
            self.draw_ghost(ghost_name, px, py)

        pac_x, pac_y, pac_dir, pac_frame = pacman
        self.draw_pacman(pac_x, pac_y, direction=pac_dir, frame=pac_frame)

        life_icon = (
            self.pacman_frames["right"][0]
            if self.pacman_frames.get("right")
            else None
        )
        hud.draw(
            surface=surface,
            score=hud_state.get("score", 0),
            highscore=hud_state.get("highscore", 0),
            lives=hud_state.get("lives", 3),
            level_num=hud_state.get("level_num", 1),
            total_levels=hud_state.get("total_levels", 1),
            time_left=hud_state.get("time_left", 0),
            life_icon=life_icon,
        )

        if overlay_state in {"paused", "victory", "game_over"}:
            self.draw_overlay(
                surface=surface,
                state=overlay_state,
                score=hud_state.get("score", 0),
>>>>>>> Miguel/logic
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
