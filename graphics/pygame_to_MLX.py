"""Módulo de ponte entre Pygame e o comportamento clássico da MLX."""

import sys
from typing import Tuple

import pygame

_key_callback = None
screen: pygame.Surface | None = None
_clock: pygame.time.Clock | None = None

KEY_LEFT = pygame.K_LEFT
KEY_RIGHT = pygame.K_RIGHT
KEY_UP = pygame.K_UP
KEY_DOWN = pygame.K_DOWN
KEY_A = pygame.K_a
KEY_D = pygame.K_d
KEY_W = pygame.K_w
KEY_S = pygame.K_s


def mlx_init() -> None:
    """Inicializa o motor do Pygame e o relógio interno."""
    global _clock
    pygame.init()
    _clock = pygame.time.Clock()


def mlx_new_window(width: int, height: int, title: str) -> pygame.Surface:
    """Cria a janela do jogo."""
    global screen
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption(title)
    return screen


def mlx_resize_window(width: int, height: int) -> pygame.Surface:
    """Atualiza o tamanho da janela mantendo a superfície global sincronizada."""
    global screen
    screen = pygame.display.set_mode((width, height))
    return screen


def mlx_key_hook(func) -> None:
    """Regista a função de callback para as teclas."""
    global _key_callback
    _key_callback = func


def mlx_handle_events(running_flag: bool) -> bool:
    """Processa os eventos pendentes do Pygame."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            if _key_callback:
                _key_callback(event.key)
    return running_flag


def mlx_clear_window(color=(0, 0, 0)) -> None:
    """Limpa o ecrã com uma cor (preto por defeito) para evitar rastos."""
    if screen is not None:
        screen.fill(color)


def mlx_sync(fps: int = 60) -> None:
    """Atualiza o ecrã (flip), bombeia os eventos da janela e controla os FPS."""
    pygame.display.flip()
    pygame.event.pump()
    if _clock is not None:
        _clock.tick(fps)


def mlx_put_image_to_window(image, x: int, y: int) -> None:
    """Desenha uma imagem no buffer da janela nas coordenadas (x, y)."""
    if screen is not None and image is not None:
        screen.blit(image, (x, y))


def mlx_load_image_from_file(path: str):
    """Carrega uma imagem individual em formato PNG/BMP."""
    try:
        return pygame.image.load(path).convert_alpha()
    except pygame.error as e:
        print(f"Erro ao carregar imagem {path}: {e}")
        return None


def mlx_loop_end() -> None:
    """Encerra o pygame e sai do programa."""
    pygame.quit()
    sys.exit()


def _compute_window_size(
    cols: int,
    rows: int,
    tile_size: int = 32,
    hud_height: int = 58,
    min_width: int = 320,
    min_height: int = 240,
) -> Tuple[int, int]:
    safe_cols = max(1, int(cols))
    safe_rows = max(1, int(rows))
    width = max(min_width, safe_cols * tile_size)
    height = max(min_height, hud_height + safe_rows * tile_size)
    return width, height


def adapt_window_to_level(
    cols: int,
    rows: int,
    tile_size: int,
    hud_height: int,
    current_surface: pygame.Surface,
    title: str = "Pac-Man",
) -> pygame.Surface:
    """Adapta a janela ao nível atual mantendo o tile_size intacto e sincroniza com mlx."""
    target_w, target_h = _compute_window_size(
        cols=cols,
        rows=rows,
        tile_size=tile_size,
        hud_height=hud_height,
    )
    if current_surface.get_size() != (target_w, target_h):
        new_surf = mlx_resize_window(target_w, target_h)
        if title:
            pygame.display.set_caption(title)
        if isinstance(new_surf, pygame.Surface):
            return new_surf
        fallback = pygame.display.get_surface()
        if fallback is not None:
            return fallback
    return current_surface
