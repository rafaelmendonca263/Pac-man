"""Ponte de display entre o módulo logic (Level/Maze) e a renderização em fullscreen."""

from typing import Any, List, Optional, Tuple
import pygame

import graphics.pygame_to_MLX as mlx
from graphics.window import GameWindow
from rendering.renderer import GameRenderer, RenderState


def extract_maze_items(maze: Any, tile_size: int) -> List[Tuple[str, int, int]]:
    """Extrai pac-gums e super pac-gums de Maze.Cell em píxeis (px, py)."""
    items: List[Tuple[str, int, int]] = []
    grid = getattr(maze, "grid", None)
    if not grid:
        return items

    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            pos = getattr(cell, "pos", (x, y))
            cell_x, cell_y = int(pos[0]), int(pos[1])
            px = cell_x * tile_size
            py = cell_y * tile_size

            if getattr(cell, "has_pacgum", False):
                items.append(("dot", px, py))
            if getattr(cell, "has_super_pacgum", False):
                items.append(("strawberry", px, py))

    return items


def _find_player_in_maze(maze: Any) -> Optional[Any]:
    """Procura uma instância de Player nos occupators de maze.grid, se existir."""
    grid = getattr(maze, "grid", None)
    if not grid:
        return None

    for row in grid:
        for cell in row:
            for occ in getattr(cell, "occupators", []):
                if type(occ).__name__ == "Player":
                    return occ
    return None


def build_level_render_state(
    level: Any,
    tile_size: int,
    total_levels: int,
    max_time: float,
    highscore: int = 0,
    debug_maze: bool = False,
) -> RenderState:
    """Constrói um RenderState a partir de um Level do módulo logic sem o alterar."""
    maze = getattr(level, "_map", None)
    manager = getattr(level, "_manager", None)
    maze_matrix = getattr(maze, "grid", [])

    items = extract_maze_items(maze, tile_size)

    ghosts_rendered: List[Tuple[str, int, int]] = []
    for ghost in getattr(level, "_ghosts", []):
        g_pos = getattr(ghost, "position", (0, 0))
        g_row, g_col = int(g_pos[0]), int(g_pos[1])
        ghosts_rendered.append(
            (type(ghost).__name__.lower(), g_col * tile_size, g_row * tile_size)
        )

    player = getattr(level, "player", getattr(level, "_player", None))
    if player is None:
        player = _find_player_in_maze(maze)

    pac_tuple: Tuple[int, int, str, int] = (0, 0, "right", 0)
    if player is not None:
        p_pos = getattr(player, "position", (0, 0))
        p_row, p_col = int(p_pos[0]), int(p_pos[1])
        pac_tuple = (
            p_col * tile_size,
            p_row * tile_size,
            str(getattr(player, "direction", "right")),
            int(getattr(player, "anim_frame", 0)),
        )

    lv_num = int(getattr(level, "_number", 0)) + 1
    score = int(getattr(manager, "player_points", 0))
    lives = int(getattr(manager, "player_lives", 3))

    hud_state = {
        "score": score,
        "highscore": max(highscore, score),
        "lives": lives,
        "level_num": lv_num,
        "total_levels": max(1, total_levels),
        "time_left": float(getattr(level, "time_left", max_time)),
    }

    return RenderState(
        maze_matrix=maze_matrix,
        items=items,
        ghosts=ghosts_rendered,
        pacman=pac_tuple,
        hud_state=hud_state,
        overlay_state=getattr(level, "overlay", None),
        debug_maze=debug_maze,
    )


def display_game_frame(
    window: GameWindow,
    renderer: GameRenderer,
    hud: Any,
    state: RenderState,
    fps: int = 60,
) -> None:
    """Limpa a janela, calcula o offset do nível e desenha todas as entidades."""
    mlx.mlx_clear_window((0, 0, 0))

    rows = len(state.maze_matrix) if state.maze_matrix else 0
    cols = len(state.maze_matrix[0]) if rows and state.maze_matrix[0] else 0

    offset_x, offset_y = window.get_level_offset(
        cols=cols,
        rows=rows,
        tile_size=renderer.tile_size,
        hud_height=renderer.hud_height,
    )

    renderer.draw_maze(
        state.maze_matrix,
        offset_x=offset_x,
        offset_y=offset_y,
        debug=state.debug_maze,
    )

    for item_name, px, py in state.items:
        renderer.draw_item(item_name, px, py, offset_x=offset_x, offset_y=offset_y)

    for ghost_name, px, py in state.ghosts:
        renderer.draw_ghost(ghost_name, px, py, offset_x=offset_x, offset_y=offset_y)

    pac_x, pac_y, pac_dir, pac_frame = state.pacman
    renderer.draw_pacman(
        pac_x,
        pac_y,
        direction=pac_dir,
        frame=pac_frame,
        offset_x=offset_x,
        offset_y=offset_y,
    )

    surface: Optional[pygame.Surface] = (
        window.screen if window.screen is not None else mlx.screen
    )
    if surface is not None and hud is not None:
        life_icon = (
            renderer.pacman_frames["right"][0]
            if renderer.pacman_frames.get("right")
            else None
        )
        hud.draw(
            surface=surface,
            score=state.hud_state.get("score", 0),
            highscore=state.hud_state.get("highscore", 0),
            lives=state.hud_state.get("lives", 3),
            level_num=state.hud_state.get("level_num", 1),
            total_levels=state.hud_state.get("total_levels", 1),
            time_left=state.hud_state.get("time_left", 0),
            life_icon=life_icon,
        )

    mlx.mlx_sync(fps)
