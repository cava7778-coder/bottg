"""
CYBERPUNK TERMINAL GAME - HUD MODULE
=====================================
Модуль 7: Система HUD (Heads-Up Display)

Содержит:
- Evangelion-inspired HUD элементы
- Информационные панели
- Индикаторы здоровья/энергии
- Систему уведомлений
- Визуализацию данных
"""

import pygame
import math
import time
from typing import List, Tuple, Optional
from dataclasses import dataclass, field


@dataclass
class Notification:
    """Уведомление на экране"""
    text: str
    duration: float
    color: str = 'terminal_green'
    timer: float = 0.0
    fade_start: float = 0.8  # Когда начинать затухание (% от duration)


@dataclass
class DataLine:
    """Строка данных для информационной панели"""
    label: str
    value: str
    color: str = 'terminal_green'


class HUD:
    """
    Heads-Up Display система
    """
    
    def __init__(self, engine, game_state):
        """
        Инициализация HUD
        
        Args:
            engine: Экземпляр игрового движка
            game_state: Состояние игры
        """
        self.engine = engine
        self.game_state = game_state
        
        # Уведомления
        self.notifications: List[Notification] = []
        
        # Настройки отображения
        self.show_hud = True
        self.hud_alpha = 255
        
        # Анимации
        self.time_accumulator = 0.0
        self.pulse_factor = 0.0
        
        # Размеры и позиции
        self.setup_layout()
        
        print("[HUD] HUD система инициализирована")
    
    def setup_layout(self):
        """Настраивает макет HUD"""
        w = self.engine.screen_width
        h = self.engine.screen_height
        
        # Позиции основных элементов
        self.positions = {
            'top_bar': (0, 0, w, 60),
            'left_panel': (0, 70, 300, h - 140),
            'right_panel': (w - 300, 70, 300, h - 140),
            'bottom_bar': (0, h - 60, w, 60),
            'health_bar': (20, 20, 250, 20),
            'energy_bar': (20, 45, 250, 15),
        }
    
    def add_notification(self, text: str, duration: float = 3.0, 
                        color: str = 'terminal_green'):
        """
        Добавляет уведомление
        
        Args:
            text: Текст уведомления
            duration: Длительность отображения
            color: Цвет текста
        """
        notification = Notification(text, duration, color)
        self.notifications.append(notification)
        print(f"[HUD] Уведомление: {text}")
    
    def update(self, delta_time: float):
        """
        Обновление HUD
        
        Args:
            delta_time: Время с предыдущего кадра
        """
        # Обновляем время для анимаций
        self.time_accumulator += delta_time
        self.pulse_factor = (math.sin(self.time_accumulator * 2) + 1) / 2
        
        # Обновляем уведомления
        for notif in self.notifications[:]:
            notif.timer += delta_time
            if notif.timer >= notif.duration:
                self.notifications.remove(notif)
    
    def render(self, surface: pygame.Surface):
        """
        Отрисовка HUD
        
        Args:
            surface: Поверхность для рисования
        """
        if not self.show_hud:
            return
        
        # Отрисовываем элементы
        self._render_top_bar(surface)
        self._render_vitals(surface)
        self._render_info_panels(surface)
        self._render_notifications(surface)
        self._render_corner_elements(surface)
    
    def _render_top_bar(self, surface: pygame.Surface):
        """Отрисовка верхней панели"""
        x, y, w, h = self.positions['top_bar']
        
        # Фон панели
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (x, y))
        
        # Верхняя граница
        pygame.draw.line(surface, self.engine.colors['terminal_green'],
                        (x, y + h - 2), (x + w, y + h - 2), 2)
        
        # Заголовок системы
        title = "◢ NEURAL INTERFACE v3.14 ◣"
        self.engine.draw_text(surface, title, (20, 15), 
                             font_name='large', color='neon_blue')
        
        # Текущее время (игровое)
        time_str = time.strftime("%H:%M:%S")
        self.engine.draw_text(surface, f"TIME: {time_str}", 
                             (w - 180, 15), font_name='medium', color='terminal_green')
        
        # Фаза игры
        phase = self.game_state.current_phase.value.upper().replace('_', ' ')
        self.engine.draw_text(surface, f"PHASE: {phase}",
                             (w - 180, 38), font_name='small', color='warning_orange')
    
    def _render_vitals(self, surface: pygame.Surface):
        """Отрисовка показателей здоровья и энергии"""
        stats = self.game_state.stats
        
        # Здоровье
        health_rect = pygame.Rect(*self.positions['health_bar'])
        self._draw_bar(surface, health_rect, stats.health, stats.max_health,
                      'terminal_green', 'error_red', "HEALTH")
        
        # Энергия
        energy_rect = pygame.Rect(*self.positions['energy_bar'])
        self._draw_bar(surface, energy_rect, stats.energy, stats.max_energy,
                      'neon_blue', 'dark_gray', "ENERGY")
    
    def _draw_bar(self, surface: pygame.Surface, rect: pygame.Rect,
                  current: int, maximum: int, color: str, bg_color: str, 
                  label: str):
        """
        Рисует полосу прогресса
        
        Args:
            surface: Поверхность
            rect: Прямоугольник полосы
            current: Текущее значение
            maximum: Максимальное значение
            color: Цвет заполнения
            bg_color: Цвет фона
            label: Метка
        """
        # Фон
        bg = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        bg.fill((*self.engine.colors[bg_color], 100))
        surface.blit(bg, rect.topleft)
        
        # Заполнение
        fill_width = int((current / maximum) * rect.width)
        if fill_width > 0:
            fill_rect = pygame.Rect(rect.x, rect.y, fill_width, rect.height)
            
            # Эффект пульсации при низком значении
            alpha = 255
            if current < maximum * 0.3:
                alpha = int(200 + 55 * self.pulse_factor)
            
            fill = pygame.Surface((fill_width, rect.height), pygame.SRCALPHA)
            fill.fill((*self.engine.colors[color], alpha))
            surface.blit(fill, fill_rect.topleft)
        
        # Граница
        pygame.draw.rect(surface, self.engine.colors[color], rect, 2)
        
        # Текст
        text = f"{label}: {current}/{maximum}"
        self.engine.draw_text(surface, text, 
                             (rect.x + 5, rect.y + 2),
                             font_name='small', color='white')
    
    def _render_info_panels(self, surface: pygame.Surface):
        """Отрисовка информационных панелей"""
        # Левая панель - статистика
        self._render_left_panel(surface)
        
        # Правая панель - инвентарь/задачи
        self._render_right_panel(surface)
    
    def _render_left_panel(self, surface: pygame.Surface):
        """Отрисовка левой панели (статистика)"""
        x, y, w, h = self.positions['left_panel']
        
        # Фон панели
        panel_bg = pygame.Surface((w, h), pygame.SRCALPHA)
        panel_bg.fill((0, 0, 0, 120))
        surface.blit(panel_bg, (x, y))
        
        # Граница
        border_color = self.engine.colors['terminal_green']
        pygame.draw.rect(surface, border_color, (x, y, w, h), 2)
        
        # Углы (Evangelion стиль)
        corner_size = 15
        corners = [
            (x, y),
            (x + w, y),
            (x, y + h),
            (x + w, y + h)
        ]
        for corner in corners:
            pygame.draw.circle(surface, border_color, corner, 4)
        
        # Заголовок
        header_y = y + 10
        self.engine.draw_text(surface, "◢ SYSTEM STATUS ◣",
                             (x + 15, header_y), font_name='medium', 
                             color='neon_blue')
        
        # Разделитель
        line_y = header_y + 25
        pygame.draw.line(surface, border_color, 
                        (x + 10, line_y), (x + w - 10, line_y), 1)
        
        # Данные
        stats = self.game_state.stats
        data_lines = [
            DataLine("ARMOR", f"{stats.armor}/{stats.max_armor}", 
                    'terminal_green' if stats.armor > 30 else 'warning_orange'),
            DataLine("AMMO", f"{stats.ammo}", 
                    'terminal_green' if stats.ammo > 10 else 'error_red'),
            DataLine("MEDKITS", f"{stats.medkits}", 'terminal_green'),
            DataLine("CREDITS", f"{stats.credits}", 'neon_blue'),
            DataLine("", "", 'terminal_green'),  # Пустая строка
            DataLine("SKILLS", "", 'neon_blue'),
            DataLine("  Hacking", f"Lv.{stats.hacking_skill}", 'terminal_green'),
            DataLine("  Combat", f"Lv.{stats.combat_skill}", 'terminal_green'),
            DataLine("  Stealth", f"Lv.{stats.stealth_skill}", 'terminal_green'),
            DataLine("  Charisma", f"Lv.{stats.charisma}", 'terminal_green'),
        ]
        
        data_y = line_y + 15
        for line in data_lines:
            if line.label:
                text = f"{line.label}: {line.value}" if line.value else line.label
                self.engine.draw_text(surface, text,
                                     (x + 20, data_y),
                                     font_name='small', color=line.color)
            data_y += 20
    
    def _render_right_panel(self, surface: pygame.Surface):
        """Отрисовка правой панели (инвентарь)"""
        x, y, w, h = self.positions['right_panel']
        
        # Фон панели
        panel_bg = pygame.Surface((w, h), pygame.SRCALPHA)
        panel_bg.fill((0, 0, 0, 120))
        surface.blit(panel_bg, (x, y))
        
        # Граница
        border_color = self.engine.colors['terminal_green']
        pygame.draw.rect(surface, border_color, (x, y, w, h), 2)
        
        # Углы
        corners = [
            (x, y),
            (x + w, y),
            (x, y + h),
            (x + w, y + h)
        ]
        for corner in corners:
            pygame.draw.circle(surface, border_color, corner, 4)
        
        # Заголовок
        header_y = y + 10
        self.engine.draw_text(surface, "◢ INVENTORY ◣",
                             (x + 15, header_y), font_name='medium',
                             color='neon_blue')
        
        # Разделитель
        line_y = header_y + 25
        pygame.draw.line(surface, border_color,
                        (x + 10, line_y), (x + w - 10, line_y), 1)
        
        # Предметы
        data_y = line_y + 15
        if self.game_state.inventory:
            for i, item in enumerate(self.game_state.inventory[:10]):  # Максимум 10 предметов
                item_text = f"▸ {item}"
                self.engine.draw_text(surface, item_text,
                                     (x + 20, data_y),
                                     font_name='small', color='terminal_green')
                data_y += 22
        else:
            self.engine.draw_text(surface, "  [EMPTY]",
                                 (x + 20, data_y),
                                 font_name='small', color='dark_gray')
    
    def _render_notifications(self, surface: pygame.Surface):
        """Отрисовка уведомлений"""
        notif_y = self.engine.screen_height - 150
        
        for notif in self.notifications:
            # Вычисляем прозрачность
            alpha = 255
            progress = notif.timer / notif.duration
            if progress > notif.fade_start:
                fade_progress = (progress - notif.fade_start) / (1 - notif.fade_start)
                alpha = int(255 * (1 - fade_progress))
            
            # Фон уведомления
            text_surface = self.engine.fonts['medium'].render(notif.text, True, 
                                                               self.engine.colors[notif.color])
            text_rect = text_surface.get_rect(center=(self.engine.screen_width // 2, notif_y))
            
            # Полупрозрачный фон
            bg_rect = text_rect.inflate(40, 20)
            bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            bg_surface.fill((0, 0, 0, min(180, alpha)))
            surface.blit(bg_surface, bg_rect.topleft)
            
            # Граница
            border_color = (*self.engine.colors[notif.color], alpha)
            pygame.draw.rect(surface, border_color, bg_rect, 2)
            
            # Текст с прозрачностью
            text_surface.set_alpha(alpha)
            surface.blit(text_surface, text_rect)
            
            notif_y -= 60
    
    def _render_corner_elements(self, surface: pygame.Surface):
        """Отрисовка элементов по углам (декоративные)"""
        w = self.engine.screen_width
        h = self.engine.screen_height
        color = self.engine.colors['terminal_green']
        
        # Верхний левый угол
        self._draw_corner_bracket(surface, 10, 70, 30, 'tl', color)
        
        # Верхний правый угол
        self._draw_corner_bracket(surface, w - 310, 70, 30, 'tr', color)
        
        # Нижний левый угол
        self._draw_corner_bracket(surface, 10, h - 100, 30, 'bl', color)
        
        # Нижний правый угол
        self._draw_corner_bracket(surface, w - 310, h - 100, 30, 'br', color)
    
    def _draw_corner_bracket(self, surface: pygame.Surface, x: int, y: int,
                            size: int, position: str, color: Tuple[int, int, int]):
        """
        Рисует угловую скобку
        
        Args:
            surface: Поверхность
            x, y: Позиция
            size: Размер
            position: Позиция ('tl', 'tr', 'bl', 'br')
            color: Цвет
        """
        thickness = 2
        
        if position == 'tl':
            # Верхний левый
            pygame.draw.line(surface, color, (x, y), (x + size, y), thickness)
            pygame.draw.line(surface, color, (x, y), (x, y + size), thickness)
        elif position == 'tr':
            # Верхний правый
            pygame.draw.line(surface, color, (x, y), (x - size, y), thickness)
            pygame.draw.line(surface, color, (x, y), (x, y + size), thickness)
        elif position == 'bl':
            # Нижний левый
            pygame.draw.line(surface, color, (x, y), (x + size, y), thickness)
            pygame.draw.line(surface, color, (x, y), (x, y - size), thickness)
        elif position == 'br':
            # Нижний правый
            pygame.draw.line(surface, color, (x, y), (x - size, y), thickness)
            pygame.draw.line(surface, color, (x, y), (x, y - size), thickness)
    
    def toggle_hud(self):
        """Переключает видимость HUD"""
        self.show_hud = not self.show_hud
        print(f"[HUD] Видимость: {self.show_hud}")


class MiniMap:
    """
    Мини-карта (опциональный элемент HUD)
    """
    
    def __init__(self, engine, size: int = 150):
        """
        Инициализация мини-карты
        
        Args:
            engine: Экземпляр движка
            size: Размер мини-карты
        """
        self.engine = engine
        self.size = size
        self.position = (engine.screen_width - size - 20, 80)
        
        # Точки интереса
        self.markers: List[Tuple[float, float, str, str]] = []  # (x, y, label, color)
        
        print("[HUD] Мини-карта инициализирована")
    
    def add_marker(self, x: float, y: float, label: str, color: str = 'terminal_green'):
        """
        Добавляет маркер на карту
        
        Args:
            x, y: Координаты (0.0 - 1.0)
            label: Метка
            color: Цвет маркера
        """
        self.markers.append((x, y, label, color))
    
    def clear_markers(self):
        """Очищает все маркеры"""
        self.markers.clear()
    
    def render(self, surface: pygame.Surface, player_x: float = 0.5, 
              player_y: float = 0.5):
        """
        Отрисовка мини-карты
        
        Args:
            surface: Поверхность
            player_x, player_y: Позиция игрока (0.0 - 1.0)
        """
        x, y = self.position
        
        # Фон
        bg = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 180))
        surface.blit(bg, (x, y))
        
        # Граница
        pygame.draw.rect(surface, self.engine.colors['terminal_green'],
                        (x, y, self.size, self.size), 2)
        
        # Сетка
        grid_color = (*self.engine.colors['terminal_green_dim'], 50)
        for i in range(1, 4):
            pos = i * (self.size // 4)
            pygame.draw.line(surface, grid_color,
                           (x + pos, y), (x + pos, y + self.size), 1)
            pygame.draw.line(surface, grid_color,
                           (x, y + pos), (x + self.size, y + pos), 1)
        
        # Маркеры
        for mx, my, label, color in self.markers:
            marker_x = x + int(mx * self.size)
            marker_y = y + int(my * self.size)
            pygame.draw.circle(surface, self.engine.colors[color],
                             (marker_x, marker_y), 4)
        
        # Позиция игрока
        player_screen_x = x + int(player_x * self.size)
        player_screen_y = y + int(player_y * self.size)
        pygame.draw.circle(surface, self.engine.colors['neon_blue'],
                         (player_screen_x, player_screen_y), 6)
        pygame.draw.circle(surface, self.engine.colors['white'],
                         (player_screen_x, player_screen_y), 3)
