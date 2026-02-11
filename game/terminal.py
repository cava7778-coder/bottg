"""
CYBERPUNK TERMINAL GAME - TERMINAL INTERFACE MODULE
====================================================
Модуль 6: Терминальный интерфейс

Содержит:
- Интерактивный терминал
- Ввод текстовых команд
- Автодополнение
- История команд
- Система меню с выбором опций
"""

import pygame
from typing import List, Dict, Callable, Optional, Tuple
from dataclasses import dataclass


@dataclass
class MenuOption:
    """Опция меню"""
    text: str
    callback: Callable
    enabled: bool = True
    description: str = ""


class Terminal:
    """
    Интерактивный терминальный интерфейс
    """
    
    def __init__(self, engine, audio):
        """
        Инициализация терминала
        
        Args:
            engine: Экземпляр игрового движка
            audio: Экземпляр аудиосистемы
        """
        self.engine = engine
        self.audio = audio
        
        # История сообщений
        self.messages: List[Tuple[str, str]] = []  # (text, color)
        self.max_messages = 50
        
        # Ввод команды
        self.input_buffer = ""
        self.input_active = True
        self.cursor_visible = True
        self.cursor_blink_timer = 0.0
        self.cursor_blink_rate = 0.5
        
        # История команд
        self.command_history: List[str] = []
        self.history_index = -1
        self.max_history = 20
        
        # Доступные команды
        self.commands: Dict[str, Callable] = {}
        
        # Режим меню
        self.menu_mode = False
        self.menu_options: List[MenuOption] = []
        self.selected_option = 0
        
        # Параметры отображения
        self.scroll_offset = 0
        self.line_height = 22
        self.prompt = "> "
        
        # Анимация печати
        self.typing_animation = False
        self.typing_text = ""
        self.typing_speed = 0.02
        self.typing_timer = 0.0
        self.typing_index = 0
        
        print("[TERMINAL] Терминал инициализирован")
    
    def register_command(self, command: str, callback: Callable, 
                        description: str = ""):
        """
        Регистрирует команду терминала
        
        Args:
            command: Имя команды
            callback: Функция обработки
            description: Описание команды
        """
        self.commands[command.lower()] = {
            'callback': callback,
            'description': description
        }
        print(f"[TERMINAL] Зарегистрирована команда: {command}")
    
    def print(self, text: str, color: str = 'terminal_green', animate: bool = False):
        """
        Выводит текст в терминал
        
        Args:
            text: Текст
            color: Цвет текста
            animate: Анимировать печать
        """
        if animate:
            self.start_typing_animation(text, color)
        else:
            self.messages.append((text, color))
            
            # Ограничиваем количество сообщений
            if len(self.messages) > self.max_messages:
                self.messages.pop(0)
            
            # Автоскролл вниз
            self._auto_scroll()
    
    def print_lines(self, lines: List[str], color: str = 'terminal_green'):
        """
        Выводит несколько строк
        
        Args:
            lines: Список строк
            color: Цвет текста
        """
        for line in lines:
            self.print(line, color)
    
    def clear(self):
        """Очищает экран терминала"""
        self.messages.clear()
        self.scroll_offset = 0
        print("[TERMINAL] Экран очищен")
    
    def start_typing_animation(self, text: str, color: str = 'terminal_green'):
        """
        Начинает анимацию печати текста
        
        Args:
            text: Текст для печати
            color: Цвет текста
        """
        self.typing_animation = True
        self.typing_text = text
        self.typing_color = color
        self.typing_timer = 0.0
        self.typing_index = 0
        self.input_active = False
    
    def update_typing_animation(self, delta_time: float):
        """
        Обновляет анимацию печати
        
        Args:
            delta_time: Время с предыдущего кадра
        """
        if not self.typing_animation:
            return
        
        self.typing_timer += delta_time
        
        while self.typing_timer >= self.typing_speed and self.typing_index < len(self.typing_text):
            self.typing_timer -= self.typing_speed
            self.typing_index += 1
            
            # Звук печати
            if self.typing_index % 3 == 0:  # Не каждую букву для производительности
                self.audio.play_ui_sound('typing')
        
        # Проверяем завершение
        if self.typing_index >= len(self.typing_text):
            self.messages.append((self.typing_text, self.typing_color))
            self.typing_animation = False
            self.input_active = True
            self._auto_scroll()
    
    def show_menu(self, title: str, options: List[MenuOption]):
        """
        Показывает меню с опциями
        
        Args:
            title: Заголовок меню
            options: Список опций
        """
        self.menu_mode = True
        self.menu_options = options
        self.selected_option = 0
        self.input_active = False
        
        # Выводим заголовок
        self.print("")
        self.print(title, 'neon_blue')
        self.print("─" * 60, 'terminal_green_dim')
        
        print(f"[TERMINAL] Показано меню: {title}")
    
    def hide_menu(self):
        """Скрывает меню"""
        self.menu_mode = False
        self.menu_options.clear()
        self.selected_option = 0
        self.input_active = True
        print("[TERMINAL] Меню скрыто")
    
    def execute_command(self, command_str: str):
        """
        Выполняет команду
        
        Args:
            command_str: Строка команды
        """
        if not command_str.strip():
            return
        
        # Добавляем в историю
        self.command_history.append(command_str)
        if len(self.command_history) > self.max_history:
            self.command_history.pop(0)
        self.history_index = len(self.command_history)
        
        # Выводим команду
        self.print(f"{self.prompt}{command_str}", 'white')
        
        # Парсим команду
        parts = command_str.strip().lower().split()
        if not parts:
            return
        
        command = parts[0]
        args = parts[1:] if len(parts) > 1 else []
        
        # Ищем и выполняем команду
        if command in self.commands:
            try:
                self.commands[command]['callback'](args)
                self.audio.play_ui_sound('select')
            except Exception as e:
                self.print(f"[ОШИБКА] {str(e)}", 'error_red')
                self.audio.play_ui_sound('error')
        else:
            self.print(f"[ОШИБКА] Команда не найдена: {command}", 'error_red')
            self.print("Введите 'help' для списка доступных команд", 'terminal_green_dim')
            self.audio.play_ui_sound('error')
    
    def handle_event(self, event: pygame.event.Event):
        """
        Обработка событий ввода
        
        Args:
            event: Событие pygame
        """
        if event.type == pygame.KEYDOWN:
            # Меню режим
            if self.menu_mode:
                self._handle_menu_input(event)
                return
            
            # Текстовый ввод
            if self.input_active:
                self._handle_text_input(event)
    
    def _handle_menu_input(self, event: pygame.event.Event):
        """
        Обработка ввода в меню
        
        Args:
            event: Событие клавиатуры
        """
        if event.key == pygame.K_UP:
            self.selected_option = (self.selected_option - 1) % len(self.menu_options)
            self.audio.play_ui_sound('beep')
        
        elif event.key == pygame.K_DOWN:
            self.selected_option = (self.selected_option + 1) % len(self.menu_options)
            self.audio.play_ui_sound('beep')
        
        elif event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
            option = self.menu_options[self.selected_option]
            if option.enabled:
                self.audio.play_ui_sound('select')
                self.hide_menu()
                option.callback()
            else:
                self.audio.play_ui_sound('error')
    
    def _handle_text_input(self, event: pygame.event.Event):
        """
        Обработка текстового ввода
        
        Args:
            event: Событие клавиатуры
        """
        if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
            # Выполняем команду
            self.execute_command(self.input_buffer)
            self.input_buffer = ""
        
        elif event.key == pygame.K_BACKSPACE:
            # Удаляем символ
            if self.input_buffer:
                self.input_buffer = self.input_buffer[:-1]
                self.audio.play_ui_sound('typing')
        
        elif event.key == pygame.K_UP:
            # Предыдущая команда из истории
            if self.command_history and self.history_index > 0:
                self.history_index -= 1
                self.input_buffer = self.command_history[self.history_index]
                self.audio.play_ui_sound('beep')
        
        elif event.key == pygame.K_DOWN:
            # Следующая команда из истории
            if self.command_history and self.history_index < len(self.command_history) - 1:
                self.history_index += 1
                self.input_buffer = self.command_history[self.history_index]
                self.audio.play_ui_sound('beep')
            elif self.history_index >= len(self.command_history) - 1:
                self.history_index = len(self.command_history)
                self.input_buffer = ""
        
        elif event.key == pygame.K_TAB:
            # Автодополнение (простая версия)
            if self.input_buffer:
                matches = [cmd for cmd in self.commands.keys() 
                          if cmd.startswith(self.input_buffer.lower())]
                if len(matches) == 1:
                    self.input_buffer = matches[0]
                    self.audio.play_ui_sound('select')
                elif len(matches) > 1:
                    self.print(f"Возможные команды: {', '.join(matches)}", 'terminal_green_dim')
                    self.audio.play_ui_sound('beep')
        
        elif event.unicode and event.unicode.isprintable():
            # Добавляем символ
            self.input_buffer += event.unicode
            self.audio.play_ui_sound('typing')
    
    def update(self, delta_time: float):
        """
        Обновление состояния терминала
        
        Args:
            delta_time: Время с предыдущего кадра
        """
        # Обновляем анимацию печати
        if self.typing_animation:
            self.update_typing_animation(delta_time)
        
        # Мигание курсора
        self.cursor_blink_timer += delta_time
        if self.cursor_blink_timer >= self.cursor_blink_rate:
            self.cursor_blink_timer = 0.0
            self.cursor_visible = not self.cursor_visible
    
    def render(self, surface: pygame.Surface):
        """
        Отрисовка терминала
        
        Args:
            surface: Поверхность для рисования
        """
        # Отступы
        padding_x = 20
        padding_y = 80
        
        # Вычисляем максимальное количество видимых строк
        available_height = self.engine.screen_height - padding_y - 100
        max_visible = available_height // self.line_height
        
        # Отрисовка сообщений
        y_offset = padding_y
        start_index = max(0, len(self.messages) - max_visible + self.scroll_offset)
        end_index = min(len(self.messages), start_index + max_visible)
        
        for i in range(start_index, end_index):
            text, color = self.messages[i]
            self.engine.draw_text(
                surface,
                text,
                (padding_x, y_offset),
                font_name='small',
                color=color
            )
            y_offset += self.line_height
        
        # Отрисовка анимации печати
        if self.typing_animation:
            partial_text = self.typing_text[:self.typing_index]
            self.engine.draw_text(
                surface,
                partial_text,
                (padding_x, y_offset),
                font_name='small',
                color=self.typing_color
            )
        
        # Отрисовка меню
        if self.menu_mode:
            self._render_menu(surface, padding_x, y_offset + self.line_height)
        
        # Отрисовка строки ввода (если не в меню)
        if self.input_active and not self.menu_mode:
            input_y = self.engine.screen_height - 60
            
            # Строка ввода
            input_text = f"{self.prompt}{self.input_buffer}"
            self.engine.draw_text(
                surface,
                input_text,
                (padding_x, input_y),
                font_name='medium',
                color='terminal_green'
            )
            
            # Курсор
            if self.cursor_visible:
                cursor_x = padding_x + self.engine.fonts['medium'].size(input_text)[0]
                self.engine.draw_text(
                    surface,
                    "█",
                    (cursor_x, input_y),
                    font_name='medium',
                    color='terminal_green'
                )
    
    def _render_menu(self, surface: pygame.Surface, x: int, y: int):
        """
        Отрисовка меню
        
        Args:
            surface: Поверхность
            x, y: Позиция меню
        """
        for i, option in enumerate(self.menu_options):
            # Определяем цвет
            if not option.enabled:
                color = 'dark_gray'
                prefix = "  "
            elif i == self.selected_option:
                color = 'neon_blue'
                prefix = "▶ "
            else:
                color = 'terminal_green'
                prefix = "  "
            
            # Номер и текст опции
            option_text = f"{prefix}{i + 1}. {option.text}"
            self.engine.draw_text(
                surface,
                option_text,
                (x, y + i * self.line_height),
                font_name='medium',
                color=color
            )
            
            # Описание (если есть)
            if option.description and i == self.selected_option:
                desc_y = y + len(self.menu_options) * self.line_height + 20
                self.engine.draw_text(
                    surface,
                    f"  {option.description}",
                    (x, desc_y),
                    font_name='small',
                    color='terminal_green_dim'
                )
    
    def _auto_scroll(self):
        """Автоматический скролл вниз"""
        available_height = self.engine.screen_height - 180
        max_visible = available_height // self.line_height
        
        if len(self.messages) > max_visible:
            self.scroll_offset = len(self.messages) - max_visible


class CommandBuilder:
    """
    Строитель команд для терминала
    """
    
    def __init__(self, terminal: Terminal):
        """
        Инициализация строителя
        
        Args:
            terminal: Экземпляр терминала
        """
        self.terminal = terminal
    
    def add_help_command(self):
        """Добавляет команду help"""
        def help_cmd(args):
            self.terminal.print("")
            self.terminal.print("═══ ДОСТУПНЫЕ КОМАНДЫ ═══", 'neon_blue')
            self.terminal.print("")
            
            for cmd, data in sorted(self.terminal.commands.items()):
                desc = data.get('description', 'Нет описания')
                self.terminal.print(f"  {cmd:<15} - {desc}", 'terminal_green')
            
            self.terminal.print("")
        
        self.terminal.register_command('help', help_cmd, 
                                      'Показать список команд')
    
    def add_clear_command(self):
        """Добавляет команду clear"""
        def clear_cmd(args):
            self.terminal.clear()
        
        self.terminal.register_command('clear', clear_cmd,
                                      'Очистить экран')
    
    def add_status_command(self, game_state):
        """
        Добавляет команду status
        
        Args:
            game_state: Состояние игры
        """
        def status_cmd(args):
            stats = game_state.stats
            self.terminal.print("")
            self.terminal.print("═══ СТАТУС СИСТЕМЫ ═══", 'neon_blue')
            self.terminal.print("")
            self.terminal.print(f"  Здоровье:  [{stats.health}/{stats.max_health}]", 'terminal_green')
            self.terminal.print(f"  Энергия:   [{stats.energy}/{stats.max_energy}]", 'terminal_green')
            self.terminal.print(f"  Броня:     [{stats.armor}/{stats.max_armor}]", 'terminal_green')
            self.terminal.print(f"  Кредиты:   {stats.credits}", 'terminal_green')
            self.terminal.print("")
        
        self.terminal.register_command('status', status_cmd,
                                      'Показать статус')
    
    def add_inventory_command(self, game_state):
        """
        Добавляет команду inventory
        
        Args:
            game_state: Состояние игры
        """
        def inv_cmd(args):
            self.terminal.print("")
            self.terminal.print("═══ ИНВЕНТАРЬ ═══", 'neon_blue')
            self.terminal.print("")
            
            if game_state.inventory:
                for i, item in enumerate(game_state.inventory, 1):
                    self.terminal.print(f"  {i}. {item}", 'terminal_green')
            else:
                self.terminal.print("  Инвентарь пуст", 'terminal_green_dim')
            
            self.terminal.print("")
        
        self.terminal.register_command('inventory', inv_cmd,
                                      'Показать инвентарь')
        self.terminal.register_command('inv', inv_cmd,
                                      'Показать инвентарь (короткая версия)')
