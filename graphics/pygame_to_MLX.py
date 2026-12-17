"""Módulo de ponte entre Pygame e o comportamento clássico da MLX."""

import pygame
import sys

_key_callback = None
screen = None
_clock = None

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

def mlx_new_window(width: int, height: int, title: str, fullscreen: bool = True):
    """Cria a janela do jogo (em fullscreen por defeito)."""
    global screen
    flags = pygame.FULLSCREEN if fullscreen else 0
    size = (0, 0) if fullscreen else (width, height)
    screen = pygame.display.set_mode(size, flags)
    pygame.display.set_caption(title)

def mlx_key_hook(func) -> None:
    """Regista a função de callback para as teclas."""
    global _key_callback
    _key_callback = func

def mlx_handle_events(running_flag: bool) -> bool:
    """Processa os eventos pendentes do Pygame."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False
            if _key_callback:
                _key_callback(event.key)
    return running_flag

def mlx_clear_window(color=(0, 0, 0)) -> None:
    """Limpa o ecrã com uma cor (preto por defeito) para evitar rastos."""
    if screen:
        screen.fill(color)

def mlx_sync(fps: int = 60) -> None:
    """Atualiza o ecrã (flip), bombeia os eventos da janela e controla os FPS."""
    pygame.display.flip()
    pygame.event.pump()
    if _clock:
        _clock.tick(fps)

def mlx_put_image_to_window(image, x: int, y: int) -> None:
    """Desenha uma imagem no buffer da janela nas coordenadas (x, y)."""
    if screen and image:
        screen.blit(image, (x, y))
        # O update por tile foi removido para evitar o congelamento do ecrã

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

def adapt_window_to_level(
    cols: int = 0,
    rows: int = 0,
    tile_size: int = 32,
    hud_height: int = 58,
    current_surface: pygame.Surface | None = None,
) -> pygame.Surface | None:
    """Compatibilidade com logic/game_loop.py mantendo a janela atual."""
    _ = (cols, rows, tile_size, hud_height)
    if current_surface is not None:
        return current_surface
    if screen is not None:
        return screen
    return pygame.display.get_surface()
