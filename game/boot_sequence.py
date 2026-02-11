"""
CYBERPUNK TERMINAL GAME - BOOT SEQUENCE MODULE
===============================================
Модуль 4: Последовательность загрузки системы

Содержит:
- Имитацию системного бута
- Проверку модулей
- Вывод ошибок и предупреждений
- Переход в терминальный режим
"""

import pygame
import random
import time
from typing import List, Tuple, Optional
from enum import Enum


class MessageType(Enum):
    """Типы сообщений загрузки"""
    INFO = "INFO"
    OK = "OK"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class BootMessage:
    """Сообщение загрузки системы"""
    
    def __init__(self, message: str, msg_type: MessageType = MessageType.INFO,
                 delay: float = 0.02, error_chance: float = 0.0):
        """
        Инициализация сообщения
        
        Args:
            message: Текст сообщения
            msg_type: Тип сообщения
            delay: Задержка перед следующим сообщением
            error_chance: Вероятность ошибки (0-1)
        """
        self.message = message
        self.msg_type = msg_type
        self.delay = delay
        self.error_chance = error_chance
        self.displayed = False
        self.sound_played = False


class BootSequence:
    """
    Класс управления последовательностью загрузки системы
    """
    
    def __init__(self, engine, audio, effects):
        """
        Инициализация последовательности загрузки
        
        Args:
            engine: Экземпляр игрового движка
            audio: Экземпляр аудиосистемы
            effects: Экземпляр системы эффектов
        """
        self.engine = engine
        self.audio = audio
        self.effects = effects
        
        # Параметры отображения
        self.scroll_offset = 0
        self.line_height = 20
        self.max_visible_lines = (engine.screen_height - 100) // self.line_height
        
        # Список сообщений
        self.messages: List[BootMessage] = []
        self.current_message_index = 0
        
        # Таймеры
        self.message_timer = 0.0
        self.boot_complete = False
        self.boot_start_time = 0.0
        
        # Статистика
        self.total_checks = 0
        self.passed_checks = 0
        self.warnings = 0
        self.errors = 0
        
        # Генерируем последовательность загрузки
        self._generate_boot_sequence()
        
        print("[BOOT] Последовательность загрузки инициализирована")
    
    def _generate_boot_sequence(self):
        """Генерирует последовательность сообщений загрузки"""
        
        # ASCII заголовок
        header = [
            "╔═══════════════════════════════════════════════════════════════╗",
            "║                                                               ║",
            "║     ███╗   ██╗███████╗██╗   ██╗██████╗  █████╗ ██╗          ║",
            "║     ████╗  ██║██╔════╝██║   ██║██╔══██╗██╔══██╗██║          ║",
            "║     ██╔██╗ ██║█████╗  ██║   ██║██████╔╝███████║██║          ║",
            "║     ██║╚██╗██║██╔══╝  ██║   ██║██╔══██╗██╔══██║██║          ║",
            "║     ██║ ╚████║███████╗╚██████╔╝██║  ██║██║  ██║███████╗     ║",
            "║     ╚═╝  ╚═══╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝     ║",
            "║                                                               ║",
            "║              TACTICAL HELMET OS v3.14.2049                   ║",
            "║                                                               ║",
            "╚═══════════════════════════════════════════════════════════════╝",
            "",
        ]
        
        for line in header:
            self.messages.append(BootMessage(line, MessageType.INFO, delay=0.03))
        
        # Системная информация
        system_info = [
            "[SYSTEM] Инициализация нейронного интерфейса...",
            "[SYSTEM] Калибровка сенсоров...",
            "[SYSTEM] Загрузка драйверов...",
            "",
            "[BIOS] Neural Interface BIOS v2.7.1",
            "[BIOS] Copyright (C) 2047-2049 NeuroCorp Systems",
            "[BIOS] ",
        ]
        
        for line in system_info:
            self.messages.append(BootMessage(line, MessageType.INFO, delay=0.05))
        
        # Проверка оборудования
        hardware_checks = [
            ("Optical Sensors", MessageType.OK, 0.0),
            ("Audio Input/Output", MessageType.OK, 0.0),
            ("Neural Link", MessageType.OK, 0.05),
            ("Targeting Computer", MessageType.OK, 0.0),
            ("Life Support Systems", MessageType.WARNING, 0.1),
            ("Emergency Systems", MessageType.OK, 0.0),
            ("Communication Array", MessageType.WARNING, 0.15),
            ("Weapons Interface", MessageType.ERROR, 0.2),
            ("Armor Integrity", MessageType.OK, 0.0),
            ("Power Core", MessageType.OK, 0.0),
        ]
        
        self.messages.append(BootMessage("", MessageType.INFO, delay=0.1))
        self.messages.append(BootMessage("[HARDWARE] Проверка оборудования:", MessageType.INFO, delay=0.1))
        
        for module, status, error_prob in hardware_checks:
            self.total_checks += 1
            msg = f"  [{module:.<40}] "
            self.messages.append(BootMessage(msg, MessageType.INFO, delay=0.05, error_chance=error_prob))
            
            if random.random() < error_prob:
                if status == MessageType.ERROR:
                    self.messages.append(BootMessage("ОШИБКА", MessageType.ERROR, delay=0.2))
                    self.errors += 1
                else:
                    self.messages.append(BootMessage("ВНИМАНИЕ", MessageType.WARNING, delay=0.15))
                    self.warnings += 1
                    self.passed_checks += 1
            else:
                self.messages.append(BootMessage("ОК", MessageType.OK, delay=0.05))
                self.passed_checks += 1
        
        # Загрузка модулей
        software_modules = [
            "Core Kernel",
            "Memory Manager",
            "Process Scheduler",
            "File System",
            "Network Stack",
            "Security Module",
            "Graphics Driver",
            "Audio Driver",
            "Neural Interface Driver",
            "Tactical AI Module",
        ]
        
        self.messages.append(BootMessage("", MessageType.INFO, delay=0.1))
        self.messages.append(BootMessage("[SOFTWARE] Загрузка модулей:", MessageType.INFO, delay=0.1))
        
        for module in software_modules:
            self.total_checks += 1
            msg = f"  Loading {module:.<40}"
            self.messages.append(BootMessage(msg, MessageType.INFO, delay=0.08))
            self.messages.append(BootMessage(" [OK]", MessageType.OK, delay=0.05))
            self.passed_checks += 1
        
        # Предупреждения системы
        warnings = [
            "",
            "[!] ВНИМАНИЕ: Обнаружены повреждения в секторе C-7",
            "[!] ВНИМАНИЕ: Связь с базой нестабильна",
            "[!] ВНИМАНИЕ: Обнаружена несанкционированная активность",
            "[!] ВНИМАНИЕ: Уровень энергии критический - 23%",
            "",
        ]
        
        for warning in warnings:
            if warning:
                self.messages.append(BootMessage(warning, MessageType.WARNING, delay=0.3))
            else:
                self.messages.append(BootMessage(warning, MessageType.INFO, delay=0.1))
        
        # Финальные сообщения
        final_messages = [
            f"[SYSTEM] Проверок пройдено: {self.passed_checks}/{self.total_checks}",
            f"[SYSTEM] Предупреждений: {self.warnings}",
            f"[SYSTEM] Ошибок: {self.errors}",
            "",
            "[SYSTEM] Загрузка завершена",
            "[SYSTEM] Добро пожаловать в систему, Оператор",
            "",
            "Нажмите ПРОБЕЛ для продолжения...",
        ]
        
        for msg in final_messages:
            msg_type = MessageType.WARNING if "Ошибок" in msg and self.errors > 0 else MessageType.INFO
            self.messages.append(BootMessage(msg, msg_type, delay=0.15))
    
    def start(self):
        """Запускает последовательность загрузки"""
        self.boot_start_time = time.time()
        self.current_message_index = 0
        self.boot_complete = False
        self.message_timer = 0.0
        
        # Воспроизводим звук включения
        self.audio.play_sound('powerup')
        
        # Запускаем фоновый амбиент
        self.audio.play_ambient('static', loops=0)
        
        print("[BOOT] Последовательность загрузки запущена")
    
    def update(self, delta_time: float):
        """
        Обновление состояния загрузки
        
        Args:
            delta_time: Время с предыдущего кадра
        """
        if self.boot_complete:
            return
        
        # Обновляем таймер сообщений
        self.message_timer += delta_time
        
        # Показываем следующее сообщение
        while (self.current_message_index < len(self.messages) and
               not self.messages[self.current_message_index].displayed):
            
            current_msg = self.messages[self.current_message_index]
            
            if self.message_timer >= current_msg.delay:
                current_msg.displayed = True
                self.message_timer = 0.0
                
                # Воспроизводим соответствующий звук
                if not current_msg.sound_played:
                    self._play_message_sound(current_msg.msg_type)
                    current_msg.sound_played = True
                
                # Автоскролл
                if self.current_message_index > self.max_visible_lines:
                    self.scroll_offset += 1
                
                self.current_message_index += 1
            else:
                break
        
        # Проверяем завершение
        if self.current_message_index >= len(self.messages):
            self.boot_complete = True
            boot_duration = time.time() - self.boot_start_time
            print(f"[BOOT] Загрузка завершена за {boot_duration:.2f} секунд")
    
    def _play_message_sound(self, msg_type: MessageType):
        """
        Воспроизводит звук в зависимости от типа сообщения
        
        Args:
            msg_type: Тип сообщения
        """
        if msg_type == MessageType.ERROR or msg_type == MessageType.CRITICAL:
            self.audio.play_ui_sound('error')
        elif msg_type == MessageType.WARNING:
            self.audio.play_ui_sound('beep')
        elif msg_type == MessageType.OK:
            self.audio.play_ui_sound('typing')
        else:
            # Случайно проигрываем typing для создания атмосферы
            if random.random() < 0.3:
                self.audio.play_ui_sound('typing')
    
    def render(self, surface: pygame.Surface):
        """
        Отрисовка последовательности загрузки
        
        Args:
            surface: Поверхность для рисования
        """
        # Черный фон
        surface.fill(self.engine.colors['bg'])
        
        # Отображаем сообщения
        y_offset = 50
        
        for i in range(self.scroll_offset, min(len(self.messages), 
                                                 self.scroll_offset + self.max_visible_lines + 5)):
            if i >= len(self.messages):
                break
            
            msg = self.messages[i]
            
            if msg.displayed:
                # Выбираем цвет в зависимости от типа
                color = self._get_message_color(msg.msg_type)
                
                # Рисуем текст
                self.engine.draw_text(
                    surface,
                    msg.message,
                    (20, y_offset),
                    font_name='small',
                    color=color
                )
                
                y_offset += self.line_height
        
        # Мигающий курсор в конце
        if self.current_message_index < len(self.messages):
            cursor_visible = int(time.time() * 2) % 2 == 0
            if cursor_visible:
                self.engine.draw_text(
                    surface,
                    "█",
                    (20, y_offset),
                    font_name='small',
                    color='terminal_green'
                )
    
    def _get_message_color(self, msg_type: MessageType) -> str:
        """
        Получить цвет для типа сообщения
        
        Args:
            msg_type: Тип сообщения
            
        Returns:
            Имя цвета
        """
        color_map = {
            MessageType.INFO: 'terminal_green',
            MessageType.OK: 'terminal_green',
            MessageType.WARNING: 'warning_orange',
            MessageType.ERROR: 'error_red',
            MessageType.CRITICAL: 'neon_pink',
        }
        return color_map.get(msg_type, 'terminal_green')
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        Обработка событий
        
        Args:
            event: Событие pygame
            
        Returns:
            True если загрузка завершена и можно переходить дальше
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and self.boot_complete:
                # Останавливаем статический шум
                self.audio.stop_ambient()
                # Воспроизводим звук подтверждения
                self.audio.play_ui_sound('success')
                return True
            
            # Пропуск загрузки (Ctrl+S)
            if event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
                print("[BOOT] Пропуск последовательности загрузки")
                # Отображаем все сообщения
                for msg in self.messages:
                    msg.displayed = True
                self.current_message_index = len(self.messages)
                self.boot_complete = True
                self.audio.stop_ambient()
                return False
        
        return False
    
    def is_complete(self) -> bool:
        """
        Проверяет, завершена ли загрузка
        
        Returns:
            True если загрузка завершена
        """
        return self.boot_complete
