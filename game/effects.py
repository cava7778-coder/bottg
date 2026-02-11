"""
CYBERPUNK TERMINAL GAME - EFFECTS MODULE
=========================================
Модуль 2: CRT-эффекты и визуальные искажения

Содержит:
- Сканлайны (scanlines)
- Шум (noise/static)
- Хроматическую аберрацию (chromatic aberration)
- Эффект мерцания
- Глитч-эффекты
- Эффект печати текста
"""

import pygame
import random
import math
from typing import Tuple, Optional


class CRTEffects:
    """
    Класс для создания CRT/терминальных визуальных эффектов
    """
    
    def __init__(self, screen_width: int, screen_height: int):
        """
        Инициализация эффектов
        
        Args:
            screen_width: Ширина экрана
            screen_height: Высота экрана
        """
        self.width = screen_width
        self.height = screen_height
        
        # Кэшированные поверхности для эффектов
        self._scanlines_surface = None
        self._noise_surface = None
        
        # Параметры эффектов
        self.scanline_intensity = 0.3
        self.noise_intensity = 0.05
        self.chromatic_offset = 2
        self.flicker_enabled = True
        self.glitch_chance = 0.001  # 0.1% шанс глитча каждый фрейм
        
        # Состояние эффектов
        self.time_accumulator = 0.0
        self.flicker_intensity = 0.0
        self.glitch_active = False
        self.glitch_timer = 0.0
        
        # Создаём статические эффекты
        self._generate_scanlines()
        
        print("[EFFECTS] CRT эффекты инициализированы")
    
    def _generate_scanlines(self):
        """Генерирует поверхность со сканлайнами"""
        self._scanlines_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Рисуем горизонтальные линии
        for y in range(0, self.height, 2):
            alpha = int(255 * self.scanline_intensity)
            pygame.draw.line(
                self._scanlines_surface,
                (0, 0, 0, alpha),
                (0, y),
                (self.width, y),
                1
            )
        
        print("[EFFECTS] Сканлайны сгенерированы")
    
    def _generate_noise(self) -> pygame.Surface:
        """
        Генерирует поверхность с шумом
        
        Returns:
            Поверхность с шумом
        """
        noise_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Генерируем случайные пиксели шума
        pixels = pygame.surfarray.pixels_alpha(noise_surface)
        
        for _ in range(int(self.width * self.height * self.noise_intensity)):
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)
            pixels[x][y] = random.randint(100, 255)
        
        del pixels  # Освобождаем locked surface
        return noise_surface
    
    def apply_chromatic_aberration(self, surface: pygame.Surface) -> pygame.Surface:
        """
        Применяет эффект хроматической аберрации
        
        Args:
            surface: Исходная поверхность
            
        Returns:
            Поверхность с эффектом
        """
        result = surface.copy()
        
        # Создаём копии для красного и синего каналов
        red_surface = surface.copy()
        blue_surface = surface.copy()
        
        # Смещаем каналы
        offset = self.chromatic_offset
        
        # Красный канал - влево
        result.blit(red_surface, (-offset, 0), special_flags=pygame.BLEND_RGB_ADD)
        
        # Синий канал - вправо
        result.blit(blue_surface, (offset, 0), special_flags=pygame.BLEND_RGB_ADD)
        
        return result
    
    def apply_scanlines(self, surface: pygame.Surface):
        """
        Применяет эффект сканлайнов
        
        Args:
            surface: Поверхность для применения эффекта
        """
        if self._scanlines_surface:
            surface.blit(self._scanlines_surface, (0, 0))
    
    def apply_noise(self, surface: pygame.Surface):
        """
        Применяет эффект шума
        
        Args:
            surface: Поверхность для применения эффекта
        """
        noise = self._generate_noise()
        surface.blit(noise, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    
    def apply_flicker(self, surface: pygame.Surface, delta_time: float):
        """
        Применяет эффект мерцания экрана
        
        Args:
            surface: Поверхность для применения эффекта
            delta_time: Время с предыдущего кадра
        """
        if not self.flicker_enabled:
            return
        
        # Обновляем время
        self.time_accumulator += delta_time
        
        # Генерируем мерцание с использованием синусоиды + шум
        base_flicker = math.sin(self.time_accumulator * 30) * 0.02
        noise_flicker = random.uniform(-0.01, 0.01)
        self.flicker_intensity = max(0, min(1, base_flicker + noise_flicker))
        
        # Применяем затемнение
        if self.flicker_intensity > 0:
            alpha = int(255 * self.flicker_intensity * 0.5)
            overlay = pygame.Surface((self.width, self.height))
            overlay.fill((0, 0, 0))
            overlay.set_alpha(alpha)
            surface.blit(overlay, (0, 0))
    
    def apply_glitch(self, surface: pygame.Surface, delta_time: float):
        """
        Применяет случайные глитч-эффекты
        
        Args:
            surface: Поверхность для применения эффекта
            delta_time: Время с предыдущего кадра
        """
        # Проверяем, нужно ли активировать глитч
        if not self.glitch_active and random.random() < self.glitch_chance:
            self.glitch_active = True
            self.glitch_timer = random.uniform(0.05, 0.2)  # Длительность глитча
        
        if self.glitch_active:
            self.glitch_timer -= delta_time
            
            if self.glitch_timer <= 0:
                self.glitch_active = False
            else:
                # Применяем различные глитч эффекты
                glitch_type = random.choice(['horizontal_shift', 'color_distortion', 'pixelation'])
                
                if glitch_type == 'horizontal_shift':
                    self._glitch_horizontal_shift(surface)
                elif glitch_type == 'color_distortion':
                    self._glitch_color_distortion(surface)
                elif glitch_type == 'pixelation':
                    self._glitch_pixelation(surface)
    
    def _glitch_horizontal_shift(self, surface: pygame.Surface):
        """Глитч: горизонтальный сдвиг полос"""
        num_bands = random.randint(3, 8)
        band_height = self.height // num_bands
        
        for i in range(num_bands):
            if random.random() < 0.5:
                y = i * band_height
                shift = random.randint(-20, 20)
                
                # Копируем полосу и смещаем её
                band = surface.subsurface((0, y, self.width, min(band_height, self.height - y)))
                band_copy = band.copy()
                
                # Очищаем область
                pygame.draw.rect(surface, (0, 0, 0), (0, y, self.width, band_height))
                
                # Рисуем со смещением
                surface.blit(band_copy, (shift, y))
    
    def _glitch_color_distortion(self, surface: pygame.Surface):
        """Глитч: искажение цветов"""
        # Создаём цветовой оверлей
        overlay = pygame.Surface((self.width, self.height))
        overlay.fill(random.choice([
            (255, 0, 255),
            (0, 255, 255),
            (255, 255, 0),
            (0, 255, 0)
        ]))
        overlay.set_alpha(random.randint(30, 80))
        surface.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    
    def _glitch_pixelation(self, surface: pygame.Surface):
        """Глитч: пикселизация области"""
        # Выбираем случайную область
        x = random.randint(0, self.width - 200)
        y = random.randint(0, self.height - 150)
        w = random.randint(100, 200)
        h = random.randint(75, 150)
        
        # Уменьшаем и увеличиваем обратно для пикселизации
        try:
            area = surface.subsurface((x, y, w, h))
            small = pygame.transform.scale(area, (w // 8, h // 8))
            pixelated = pygame.transform.scale(small, (w, h))
            surface.blit(pixelated, (x, y))
        except:
            pass  # Игнорируем ошибки если область выходит за границы
    
    def apply_vignette(self, surface: pygame.Surface, intensity: float = 0.5):
        """
        Применяет эффект виньетирования (затемнение по краям)
        
        Args:
            surface: Поверхность для применения эффекта
            intensity: Интенсивность эффекта (0-1)
        """
        vignette = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        center_x = self.width // 2
        center_y = self.height // 2
        max_radius = math.sqrt(center_x**2 + center_y**2)
        
        # Создаём радиальный градиент
        for y in range(0, self.height, 4):
            for x in range(0, self.width, 4):
                distance = math.sqrt((x - center_x)**2 + (y - center_y)**2)
                alpha = int((distance / max_radius) * 255 * intensity)
                alpha = min(alpha, 255)
                
                pygame.draw.circle(vignette, (0, 0, 0, alpha), (x, y), 2)
        
        surface.blit(vignette, (0, 0))
    
    def apply_all(self, surface: pygame.Surface, delta_time: float, 
                  chromatic: bool = True, scanlines: bool = True,
                  noise: bool = True, flicker: bool = True,
                  glitch: bool = True, vignette: bool = True):
        """
        Применяет все эффекты
        
        Args:
            surface: Поверхность для применения эффектов
            delta_time: Время с предыдущего кадра
            chromatic: Применять хроматическую аберрацию
            scanlines: Применять сканлайны
            noise: Применять шум
            flicker: Применять мерцание
            glitch: Применять глитч
            vignette: Применять виньетирование
        """
        # Хроматическая аберрация (сильно влияет на производительность, используем редко)
        if chromatic and random.random() < 0.1:
            surface = self.apply_chromatic_aberration(surface)
        
        # Сканлайны
        if scanlines:
            self.apply_scanlines(surface)
        
        # Шум
        if noise:
            self.apply_noise(surface)
        
        # Мерцание
        if flicker:
            self.apply_flicker(surface, delta_time)
        
        # Глитч
        if glitch:
            self.apply_glitch(surface, delta_time)
        
        # Виньетирование (применяем реже для производительности)
        if vignette and random.random() < 0.2:
            self.apply_vignette(surface, 0.3)


class TextAnimator:
    """
    Класс для анимации текста (эффект печатания)
    """
    
    def __init__(self):
        """Инициализация аниматора текста"""
        self.animations = {}
        self.next_id = 0
        print("[EFFECTS] Аниматор текста инициализирован")
    
    def start_animation(self, text: str, speed: float = 0.05) -> int:
        """
        Запускает анимацию печати текста
        
        Args:
            text: Полный текст
            speed: Скорость печати (секунд на символ)
            
        Returns:
            ID анимации
        """
        anim_id = self.next_id
        self.next_id += 1
        
        self.animations[anim_id] = {
            'text': text,
            'speed': speed,
            'current_index': 0,
            'timer': 0.0,
            'completed': False
        }
        
        return anim_id
    
    def update(self, anim_id: int, delta_time: float) -> str:
        """
        Обновляет анимацию
        
        Args:
            anim_id: ID анимации
            delta_time: Время с предыдущего кадра
            
        Returns:
            Текущий видимый текст
        """
        if anim_id not in self.animations:
            return ""
        
        anim = self.animations[anim_id]
        
        if anim['completed']:
            return anim['text']
        
        anim['timer'] += delta_time
        
        # Проверяем, нужно ли показать следующий символ
        while anim['timer'] >= anim['speed'] and anim['current_index'] < len(anim['text']):
            anim['timer'] -= anim['speed']
            anim['current_index'] += 1
        
        # Проверяем завершение
        if anim['current_index'] >= len(anim['text']):
            anim['completed'] = True
        
        return anim['text'][:anim['current_index']]
    
    def is_completed(self, anim_id: int) -> bool:
        """
        Проверяет, завершена ли анимация
        
        Args:
            anim_id: ID анимации
            
        Returns:
            True если завершена
        """
        if anim_id not in self.animations:
            return True
        return self.animations[anim_id]['completed']
    
    def skip_animation(self, anim_id: int):
        """
        Пропускает анимацию (показывает весь текст сразу)
        
        Args:
            anim_id: ID анимации
        """
        if anim_id in self.animations:
            anim = self.animations[anim_id]
            anim['current_index'] = len(anim['text'])
            anim['completed'] = True
    
    def remove_animation(self, anim_id: int):
        """
        Удаляет анимацию
        
        Args:
            anim_id: ID анимации
        """
        if anim_id in self.animations:
            del self.animations[anim_id]


class ParticleSystem:
    """
    Простая система частиц для эффектов
    """
    
    def __init__(self):
        """Инициализация системы частиц"""
        self.particles = []
        print("[EFFECTS] Система частиц инициализирована")
    
    def emit(self, x: int, y: int, color: Tuple[int, int, int], 
             count: int = 10, speed: float = 100.0):
        """
        Создаёт частицы
        
        Args:
            x, y: Позиция эмиссии
            color: Цвет частиц
            count: Количество частиц
            speed: Скорость частиц
        """
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            velocity_x = math.cos(angle) * random.uniform(speed * 0.5, speed)
            velocity_y = math.sin(angle) * random.uniform(speed * 0.5, speed)
            
            self.particles.append({
                'x': float(x),
                'y': float(y),
                'vx': velocity_x,
                'vy': velocity_y,
                'color': color,
                'lifetime': random.uniform(0.5, 1.5),
                'max_lifetime': random.uniform(0.5, 1.5)
            })
    
    def update(self, delta_time: float):
        """
        Обновляет все частицы
        
        Args:
            delta_time: Время с предыдущего кадра
        """
        for particle in self.particles[:]:
            particle['x'] += particle['vx'] * delta_time
            particle['y'] += particle['vy'] * delta_time
            particle['lifetime'] -= delta_time
            
            # Гравитация
            particle['vy'] += 200 * delta_time
            
            # Удаляем мёртвые частицы
            if particle['lifetime'] <= 0:
                self.particles.remove(particle)
    
    def render(self, surface: pygame.Surface):
        """
        Рендерит все частицы
        
        Args:
            surface: Поверхность для рисования
        """
        for particle in self.particles:
            # Вычисляем прозрачность на основе оставшейся жизни
            alpha = int((particle['lifetime'] / particle['max_lifetime']) * 255)
            color = particle['color'] + (alpha,)
            
            # Рисуем частицу
            pos = (int(particle['x']), int(particle['y']))
            pygame.draw.circle(surface, color, pos, 2)
