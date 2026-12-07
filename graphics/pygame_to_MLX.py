"""Módulo de ponte entre Pygame e o comportamento clássico da MLX."""

import pygame
import sys

_key_callback = None
screen = None

def mlx_init() -> None:
    """Inicializa o motor do Pygame."""
    pygame.init()

def mlx_new_window(width: int, height: int, title: str):
    """Cria a janela do jogo."""
    global screen
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption(title)

def mlx_key_hook(func) -> None:
    """Regista a função de callback para as teclas."""
    global _key_callback
    _key_callback = func

def mlx_handle_events(running_flag: bool) -> bool:
    """
    Processa os eventos pendentes do Pygame (fecho de janela, teclas, etc.)
    e dispara os hooks respetivos.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        elif event.type == pygame.KEYDOWN:
            if _key_callback:
                _key_callback(event.key)
    return running_flag

def mlx_put_image_to_window(image, x: int, y: int) -> None:
    """Desenha uma imagem na janela nas coordenadas (x, y)."""
    if screen and image:
        screen.blit(image, (x, y))
        pygame.display.update((x, y, image.get_width(), image.get_height()))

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