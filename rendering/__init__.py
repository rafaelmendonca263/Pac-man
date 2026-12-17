"""Módulo rendering - traduz o estado do jogo em chamadas gráficas da MLX."""

from .renderer import GameRenderer, RenderState
from .hud import HudRenderer

__all__ = [
    'GameRenderer',
    'RenderState',
    'HudRenderer',
]
