"""
Cyberpunk Terminal Game
========================

Модульная текстовая приключенческая игра в стиле киберпанк
с CRT эффектами и Evangelion-inspired HUD.
"""

__version__ = "1.0.0"
__author__ = "Roo Code"

# Экспортируем основные классы для удобного импорта
from .engine import Engine, GameState, init_engine, get_engine
from .audio import AudioSystem, init_audio, get_audio
from .effects import CRTEffects, TextAnimator, ParticleSystem
from .boot_sequence import BootSequence
from .game_state import GameState as PlayerGameState, SaveSystem, init_game_state
from .terminal import Terminal, CommandBuilder
from .hud import HUD, MiniMap
from .story import Story

__all__ = [
    'Engine',
    'GameState', 
    'AudioSystem',
    'CRTEffects',
    'TextAnimator',
    'ParticleSystem',
    'BootSequence',
    'PlayerGameState',
    'SaveSystem',
    'Terminal',
    'CommandBuilder',
    'HUD',
    'MiniMap',
    'Story',
    'init_engine',
    'get_engine',
    'init_audio',
    'get_audio',
    'init_game_state',
]
