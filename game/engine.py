"""
CYBERPUNK TERMINAL GAME - ENGINE MODULE
========================================
Модуль 1: Базовый игровой движок

Содержит:
- Инициализацию Pygame
- Управление окном (fullscreen borderless)
- Основной игровой цикл
- Систему событий
- Управление FPS
- Базовые утилиты рендеринга
"""

import pygame
import sys
from typing import Optional, Tuple, Callable
from enum import Enum


class GameState(Enum):
    """Перечисление возможных состояний игры"""
    BOOT = "boot"
    TERMINAL = "terminal"
    PLAYING = "playing"
    INVENTORY = "inventory"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    ENDING = "ending"


class Engine:
    """
    Основной класс игрового движка.
    Управляет инициализацией, главным циклом и базовыми системами.
    """
    
    def __init__(self, title: str = "CYBERPUNK TERMINAL", target_fps: int = 60):
        """
        Инициализация движка
        
        Args:
            title: Заголовок окна
            target_fps: Целевой FPS
        """
        # Инициализация Pygame
        pygame.init()
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        
        # Параметры окна
        self.title = title
        self.target_fps = target_fps
        
        # Получаем размеры экрана
        display_info = pygame.display.Info()
        self.screen_width = display_info.current_w
        self.screen_height = display_info.current_h
        
        # Создаём borderless fullscreen окно
        self.screen = pygame.display.set_mode(
            (self.screen_width, self.screen_height),
            pygame.NOFRAME | pygame.FULLSCREEN
        )
        pygame.display.set_caption(self.title)
        
        # Основная поверхность для рендеринга
        self.display_surface = pygame.Surface((self.screen_width, self.screen_height))
        
        # Часы для контроля FPS
        self.clock = pygame.Clock()
        
        # Состояние движка
        self.running = False
        self.current_state: GameState = GameState.BOOT
        self.delta_time: float = 0.0
        self.frame_count: int = 0
        
        # Обработчики состояний
        self.state_handlers = {}
        
        # Глобальные флаги
        self.show_fps = False
        self.allow_escape = True
        
        # Шрифты
        self._init_fonts()
        
        # Цветовая палитра киберпанк
        self.colors = {
            'bg': (0, 0, 0),
            'terminal_green': (0, 255, 65),
            'terminal_green_dim': (0, 150, 40),
            'neon_blue': (0, 240, 255),
            'neon_pink': (255, 0, 127),
            'warning_orange': (255, 165, 0),
            'error_red': (255, 0, 0),
            'white': (255, 255, 255),
            'gray': (128, 128, 128),
            'dark_gray': (64, 64, 64),
        }
        
        # События пользователя
        self.custom_events = {}
        
        print(f"[ENGINE] Инициализация завершена: {self.screen_width}x{self.screen_height} @ {self.target_fps}fps")
    
    def _init_fonts(self):
        """Инициализация шрифтов для терминального интерфейса"""
        # Пытаемся найти моноширинные шрифты
        monospace_fonts = [
            'couriernew',
            'consolas',
            'monaco',
            'courier',
            'monospace',
            'dejavusansmono',
        ]
        
        # Разные размеры шрифтов
        self.fonts = {
            'small': None,
            'medium': None,
            'large': None,
            'title': None,
        }
        
        font_found = None
        for font_name in monospace_fonts:
            if pygame.font.match_font(font_name):
                font_found = font_name
                break
        
        if font_found:
            self.fonts['small'] = pygame.font.SysFont(font_found, 14)
            self.fonts['medium'] = pygame.font.SysFont(font_found, 18)
            self.fonts['large'] = pygame.font.SysFont(font_found, 24)
            self.fonts['title'] = pygame.font.SysFont(font_found, 36, bold=True)
            print(f"[ENGINE] Шрифт установлен: {font_found}")
        else:
            # Fallback на дефолтный шрифт
            self.fonts['small'] = pygame.font.Font(None, 14)
            self.fonts['medium'] = pygame.font.Font(None, 18)
            self.fonts['large'] = pygame.font.Font(None, 24)
            self.fonts['title'] = pygame.font.Font(None, 36)
            print("[ENGINE] Используется системный шрифт по умолчанию")
    
    def register_state_handler(self, state: GameState, 
                               update_func: Callable, 
                               render_func: Callable):
        """
        Регистрирует обработчики для конкретного состояния игры
        
        Args:
            state: Состояние игры
            update_func: Функция обновления логики
            render_func: Функция рендеринга
        """
        self.state_handlers[state] = {
            'update': update_func,
            'render': render_func
        }
        print(f"[ENGINE] Зарегистрирован обработчик для состояния: {state.value}")
    
    def change_state(self, new_state: GameState):
        """
        Изменяет текущее состояние игры
        
        Args:
            new_state: Новое состояние
        """
        print(f"[ENGINE] Смена состояния: {self.current_state.value} -> {new_state.value}")
        self.current_state = new_state
    
    def handle_events(self) -> bool:
        """
        Обрабатывает события Pygame
        
        Returns:
            False если нужно выйти из игры, иначе True
        """
        for event in pygame.event.get():
            # Выход из игры
            if event.type == pygame.QUIT:
                return False
            
            # ESC для выхода (если разрешено)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and self.allow_escape:
                    return False
                
                # F1 для переключения отображения FPS
                if event.key == pygame.K_F1:
                    self.show_fps = not self.show_fps
            
            # Передаём событие текущему обработчику состояния
            if self.current_state in self.state_handlers:
                handler = self.state_handlers[self.current_state]
                if 'event' in handler:
                    handler['event'](event)
        
        return True
    
    def update(self):
        """Обновление логики игры в зависимости от текущего состояния"""
        if self.current_state in self.state_handlers:
            handler = self.state_handlers[self.current_state]
            if 'update' in handler:
                handler['update'](self.delta_time)
    
    def render(self):
        """Рендеринг игры в зависимости от текущего состояния"""
        # Очищаем экран
        self.display_surface.fill(self.colors['bg'])
        
        # Рендерим текущее состояние
        if self.current_state in self.state_handlers:
            handler = self.state_handlers[self.current_state]
            if 'render' in handler:
                handler['render'](self.display_surface)
        
        # Показываем FPS если включено
        if self.show_fps:
            self._render_fps()
        
        # Копируем на экран
        self.screen.blit(self.display_surface, (0, 0))
        pygame.display.flip()
    
    def _render_fps(self):
        """Отображает FPS в углу экрана"""
        fps = int(self.clock.get_fps())
        color = self.colors['terminal_green'] if fps >= self.target_fps * 0.9 else self.colors['warning_orange']
        fps_text = self.fonts['small'].render(f"FPS: {fps}", True, color)
        self.display_surface.blit(fps_text, (10, 10))
    
    def run(self):
        """Основной игровой цикл"""
        self.running = True
        print("[ENGINE] Запуск игрового цикла")
        
        while self.running:
            # Обработка событий
            if not self.handle_events():
                self.running = False
                continue
            
            # Вычисляем delta time
            self.delta_time = self.clock.tick(self.target_fps) / 1000.0
            self.frame_count += 1
            
            # Обновление логики
            self.update()
            
            # Рендеринг
            self.render()
        
        # Завершение
        self.quit()
    
    def quit(self):
        """Корректное завершение работы движка"""
        print("[ENGINE] Завершение работы...")
        pygame.mixer.quit()
        pygame.quit()
        sys.exit()
    
    def draw_text(self, surface: pygame.Surface, text: str, 
                  position: Tuple[int, int], 
                  font_name: str = 'medium',
                  color: str = 'terminal_green',
                  centered: bool = False):
        """
        Утилита для рисования текста
        
        Args:
            surface: Поверхность для рисования
            text: Текст
            position: Позиция (x, y)
            font_name: Имя шрифта из self.fonts
            color: Имя цвета из self.colors
            centered: Центрировать ли текст относительно позиции
        """
        font = self.fonts.get(font_name, self.fonts['medium'])
        text_color = self.colors.get(color, self.colors['terminal_green'])
        
        text_surface = font.render(text, True, text_color)
        text_rect = text_surface.get_rect()
        
        if centered:
            text_rect.center = position
        else:
            text_rect.topleft = position
        
        surface.blit(text_surface, text_rect)
        return text_rect
    
    def draw_box(self, surface: pygame.Surface, rect: pygame.Rect,
                 border_color: str = 'terminal_green',
                 bg_color: Optional[str] = None,
                 border_width: int = 2):
        """
        Рисует рамку (киберпанк стиль)
        
        Args:
            surface: Поверхность для рисования
            rect: Прямоугольник
            border_color: Цвет границы
            bg_color: Цвет фона (опционально)
            border_width: Толщина границы
        """
        # Фон
        if bg_color:
            bg = self.colors.get(bg_color, self.colors['bg'])
            pygame.draw.rect(surface, bg, rect)
        
        # Граница
        border = self.colors.get(border_color, self.colors['terminal_green'])
        pygame.draw.rect(surface, border, rect, border_width)
        
        # Углы (киберпанк эффект)
        corner_size = 10
        corners = [
            rect.topleft,
            (rect.right, rect.top),
            rect.bottomleft,
            (rect.right, rect.bottom)
        ]
        
        for corner in corners:
            pygame.draw.circle(surface, border, corner, 3)
    
    def get_center(self) -> Tuple[int, int]:
        """Возвращает центр экрана"""
        return (self.screen_width // 2, self.screen_height // 2)
    
    def fade_surface(self, surface: pygame.Surface, alpha: int):
        """
        Применяет fade эффект к поверхности
        
        Args:
            surface: Поверхность
            alpha: Прозрачность (0-255)
        """
        fade = pygame.Surface((self.screen_width, self.screen_height))
        fade.fill((0, 0, 0))
        fade.set_alpha(alpha)
        surface.blit(fade, (0, 0))


# Глобальный экземпляр движка (создаётся в main.py)
engine_instance: Optional[Engine] = None


def get_engine() -> Engine:
    """Получить глобальный экземпляр движка"""
    global engine_instance
    if engine_instance is None:
        raise RuntimeError("Engine не инициализирован! Вызовите init_engine() сначала.")
    return engine_instance


def init_engine(title: str = "CYBERPUNK TERMINAL", target_fps: int = 60) -> Engine:
    """
    Инициализирует глобальный экземпляр движка
    
    Args:
        title: Заголовок окна
        target_fps: Целевой FPS
    
    Returns:
        Экземпляр движка
    """
    global engine_instance
    engine_instance = Engine(title, target_fps)
    return engine_instance
