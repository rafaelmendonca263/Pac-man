"""MLX compatibility layer using Pygame internally.

No other module in the project should import or reference pygame.
"""

import sys
from typing import Any, Callable, Dict, Optional
import pygame

# Dicionários e variáveis internas para gerir janelas, imagens e spritesheets
_WINDOW: Optional[Any] = None
_IMAGES: Dict[int, Any] = {}
_image_counter: int = 0
_SPRITESHEET: Optional[Any] = None
TILE_SIZE = 24  # Dimensão padrão de cada tile (24x24 px)


def mlx_init() -> None:
    """Initialize the graphical system."""
    pygame.init()


def mlx_new_window(width: int, height: int, title: str) -> None:
    """Create a new graphical window."""
    global _WINDOW
    _WINDOW = pygame.display.set_mode((width, height))
    pygame.display.set_caption(title)


def mlx_xpm_file_to_image(path: str) -> int:
    """Carrega uma imagem individual (PNG/XPM) e retorna um ID inteiro opaco (void*)."""
    global _image_counter, _IMAGES
    image = pygame.image.load(path).convert_alpha()
    
    img_id = _image_counter
    _IMAGES[img_id] = image
    _image_counter += 1
    return img_id


def mlx_load_spritesheet(path: str) -> None:
    """Carrega a imagem global da spritesheet no arranque do motor."""
    global _SPRITESHEET
    try:
        _SPRITESHEET = pygame.image.load(path).convert_alpha()
    except pygame.error as e:
        print(f"Erro ao carregar a spritesheet em {path}: {e}")


def mlx_get_tile_from_sheet(col: int, row: int) -> int:
    """Corta um tile da spritesheet pelas coordenadas da grelha (col, row)

    e retorna um ID opaco para ser usado no renderer.
    """
    global _image_counter, _IMAGES, _SPRITESHEET
    if _SPRITESHEET is None:
        raise RuntimeError("Spritesheet não foi carregada! Chama mlx_load_spritesheet primeiro.")
    
    rect = pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    sub_surface = _SPRITESHEET.subsurface(rect)
    
    img_id = _image_counter
    _IMAGES[img_id] = sub_surface
    _image_counter += 1
    return img_id


def mlx_put_image_to_window(img_id: int, x: int, y: int) -> None:
    """Draw an image onto the main window using its ID."""
    global _WINDOW, _IMAGES
    if _WINDOW is not None and img_id in _IMAGES:
        _WINDOW.blit(_IMAGES[img_id], (x, y))


def mlx_key_hook(callback: Callable[[int], None]) -> None:
    """Handle keyboard input events."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            mlx_loop_end()
            sys.exit(0)
        elif event.type == pygame.KEYDOWN:
            callback(event.key)


def mlx_loop_end() -> None:
    """Safely quit the graphics engine."""
    pygame.quit()
