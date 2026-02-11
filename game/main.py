#!/usr/bin/env python3
"""
CYBERPUNK TERMINAL GAME - MAIN MODULE
======================================
Модуль 9: Главный файл - интеграция всех систем

Точка входа в игру.
Объединяет все модули в единое целое.
"""

import sys
import os

# Добавляем путь к модулям
sys.path.insert(0, os.path.dirname(__file__))

from engine import init_engine, GameState as EngineGameState
from audio import init_audio
from effects import CRTEffects, TextAnimator
from boot_sequence import BootSequence
from game_state import init_game_state, get_save_system
from terminal import Terminal, CommandBuilder
from hud import HUD
from story import Story


class Game:
    """
    Главный класс игры - координирует все системы
    """
    
    def __init__(self):
        """Инициализация игры"""
        print("\n" + "="*60)
        print("CYBERPUNK TERMINAL GAME - Инициализация")
        print("="*60 + "\n")
        
        # Инициализируем движок
        self.engine = init_engine("◢ NEURAL INTERFACE ◣", target_fps=60)
        
        # Инициализируем аудио
        self.audio = init_audio(master_volume=0.7)
        
        # Инициализируем эффекты
        self.effects = CRTEffects(self.engine.screen_width, self.engine.screen_height)
        self.text_animator = TextAnimator()
        
        # Инициализируем состояние игры
        self.game_state = init_game_state()
        self.save_system = get_save_system()
        
        # Инициализируем терминал
        self.terminal = Terminal(self.engine, self.audio)
        
        # Инициализируем HUD
        self.hud = HUD(self.engine, self.game_state)
        
        # Инициализируем сюжет
        self.story = Story(self.game_state, self.terminal, self.audio, self.hud)
        
        # Boot sequence
        self.boot_sequence = BootSequence(self.engine, self.audio, self.effects)
        
        # Регистрируем команды
        self._setup_commands()
        
        # Регистрируем обработчики состояний
        self._setup_state_handlers()
        
        # Флаги
        self.show_effects = True
        
        print("\n[GAME] Инициализация завершена")
        print("="*60 + "\n")
    
    def _setup_commands(self):
        """Настраивает команды терминала"""
        builder = CommandBuilder(self.terminal)
        
        # Базовые команды
        builder.add_help_command()
        builder.add_clear_command()
        builder.add_status_command(self.game_state)
        builder.add_inventory_command(self.game_state)
        
        # Команды игры
        self.terminal.register_command('start', 
            lambda args: self.start_new_game(),
            'Начать новую игру')
        
        self.terminal.register_command('continue',
            lambda args: self.continue_game(),
            'Продолжить игру')
        
        self.terminal.register_command('save',
            lambda args: self.save_game(),
            'Сохранить игру')
        
        self.terminal.register_command('load',
            lambda args: self.load_game(),
            'Загрузить игру')
        
        self.terminal.register_command('menu',
            lambda args: self.show_main_menu(),
            'Главное меню')
        
        self.terminal.register_command('quit',
            lambda args: self.quit_game(),
            'Выйти из игры')
        
        self.terminal.register_command('effects',
            lambda args: self.toggle_effects(),
            'Переключить CRT эффекты')
        
        # Команды отладки
        self.terminal.register_command('skip',
            lambda args: self.skip_boot(),
            'Пропустить загрузку (отладка)')
    
    def _setup_state_handlers(self):
        """Настраивает обработчики состояний"""
        # BOOT состояние
        self.engine.register_state_handler(
            EngineGameState.BOOT,
            lambda dt: self.update_boot(dt),
            lambda surf: self.render_boot(surf)
        )
        
        # TERMINAL состояние
        self.engine.register_state_handler(
            EngineGameState.TERMINAL,
            lambda dt: self.update_terminal(dt),
            lambda surf: self.render_terminal(surf)
        )
        
        # PLAYING состояние
        self.engine.register_state_handler(
            EngineGameState.PLAYING,
            lambda dt: self.update_playing(dt),
            lambda surf: self.render_playing(surf)
        )
    
    # ============== СОСТОЯНИЕ: BOOT ==============
    
    def update_boot(self, delta_time: float):
        """Обновление состояния загрузки"""
        self.boot_sequence.update(delta_time)
    
    def render_boot(self, surface):
        """Рендеринг состояния загрузки"""
        self.boot_sequence.render(surface)
        
        # Применяем эффекты
        if self.show_effects:
            self.effects.apply_all(surface, self.engine.delta_time)
    
    def handle_boot_event(self, event):
        """Обработка событий в состоянии загрузки"""
        if self.boot_sequence.handle_event(event):
            # Загрузка завершена, переходим в терминал
            self.engine.change_state(EngineGameState.TERMINAL)
            self.show_main_menu()
    
    # ============== СОСТОЯНИЕ: TERMINAL ==============
    
    def update_terminal(self, delta_time: float):
        """Обновление терминала"""
        self.terminal.update(delta_time)
        self.hud.update(delta_time)
    
    def render_terminal(self, surface):
        """Рендеринг терминала"""
        self.terminal.render(surface)
        self.hud.render(surface)
        
        # Применяем эффекты
        if self.show_effects:
            self.effects.apply_all(surface, self.engine.delta_time,
                                  chromatic=False,  # Отключаем хроматику для производительности
                                  glitch=True,
                                  vignette=False)
    
    def handle_terminal_event(self, event):
        """Обработка событий в терминале"""
        self.terminal.handle_event(event)
    
    # ============== СОСТОЯНИЕ: PLAYING ==============
    
    def update_playing(self, delta_time: float):
        """Обновление игрового процесса"""
        self.terminal.update(delta_time)
        self.hud.update(delta_time)
        self.game_state.play_time_seconds += delta_time
    
    def render_playing(self, surface):
        """Рендеринг игрового процесса"""
        self.terminal.render(surface)
        self.hud.render(surface)
        
        # Применяем эффекты
        if self.show_effects:
            self.effects.apply_all(surface, self.engine.delta_time,
                                  chromatic=False,
                                  glitch=True,
                                  vignette=False)
    
    def handle_playing_event(self, event):
        """Обработка событий в игре"""
        self.terminal.handle_event(event)
    
    # ============== КОМАНДЫ ==============
    
    def show_main_menu(self):
        """Показывает главное меню"""
        self.terminal.clear()
        self.terminal.print("", 'terminal_green')
        self.terminal.print("═══════════════════════════════════════════════════", 'neon_blue')
        self.terminal.print("       ◢ NEURAL INTERFACE v3.14 - ГЛАВНОЕ МЕНЮ ◣", 'neon_blue')
        self.terminal.print("═══════════════════════════════════════════════════", 'neon_blue')
        self.terminal.print("", 'terminal_green')
        self.terminal.print("  Доступные команды:", 'terminal_green')
        self.terminal.print("", 'terminal_green')
        self.terminal.print("  start      - Начать новую игру", 'terminal_green')
        
        if self.save_system.save_exists():
            self.terminal.print("  continue   - Продолжить игру", 'terminal_green')
            self.terminal.print("  load       - Загрузить сохранение", 'terminal_green')
        
        self.terminal.print("  help       - Список всех команд", 'terminal_green')
        self.terminal.print("  effects    - Переключить CRT эффекты", 'terminal_green')
        self.terminal.print("  quit       - Выход", 'terminal_green')
        self.terminal.print("", 'terminal_green')
        self.terminal.print("═══════════════════════════════════════════════════", 'neon_blue')
        self.terminal.print("", 'terminal_green')
        
        # Запускаем амбиент
        self.audio.play_ambient('ambient', loops=-1)
    
    def start_new_game(self):
        """Начинает новую игру"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("[СИСТЕМА] Инициализация новой миссии...", 'neon_blue')
        self.audio.play_ui_sound('powerup')
        
        # Сбрасываем состояние
        self.game_state = init_game_state()
        self.hud.game_state = self.game_state
        self.story.game_state = self.game_state
        
        # Переходим в игровой режим
        self.engine.change_state(EngineGameState.PLAYING)
        
        # Запускаем сюжет
        self.story.start_event('intro')
    
    def continue_game(self):
        """Продолжает последнюю игру"""
        if self.save_system.save_exists():
            if self.load_game():
                self.terminal.print("", 'terminal_green')
                self.terminal.print("[СИСТЕМА] Игра продолжена", 'terminal_green')
                self.engine.change_state(EngineGameState.PLAYING)
        else:
            self.terminal.print("", 'terminal_green')
            self.terminal.print("[ОШИБКА] Нет доступных сохранений", 'error_red')
            self.audio.play_ui_sound('error')
    
    def save_game(self):
        """Сохраняет игру"""
        if self.save_system.save_game(self.game_state):
            self.terminal.print("", 'terminal_green')
            self.terminal.print("[СИСТЕМА] Игра сохранена", 'terminal_green')
            self.hud.add_notification("Игра сохранена", 2.0, 'neon_blue')
            self.audio.play_ui_sound('success')
        else:
            self.terminal.print("", 'terminal_green')
            self.terminal.print("[ОШИБКА] Не удалось сохранить игру", 'error_red')
            self.audio.play_ui_sound('error')
    
    def load_game(self):
        """Загружает игру"""
        if self.save_system.load_game(self.game_state):
            self.terminal.print("", 'terminal_green')
            self.terminal.print("[СИСТЕМА] Игра загружена", 'terminal_green')
            self.audio.play_ui_sound('success')
            return True
        else:
            self.terminal.print("", 'terminal_green')
            self.terminal.print("[ОШИБКА] Не удалось загрузить игру", 'error_red')
            self.audio.play_ui_sound('error')
            return False
    
    def toggle_effects(self):
        """Переключает эффекты"""
        self.show_effects = not self.show_effects
        status = "включены" if self.show_effects else "выключены"
        self.terminal.print("", 'terminal_green')
        self.terminal.print(f"[СИСТЕМА] CRT эффекты {status}", 'terminal_green')
        self.audio.play_ui_sound('select')
    
    def skip_boot(self):
        """Пропускает загрузку (отладка)"""
        if self.engine.current_state == EngineGameState.BOOT:
            self.engine.change_state(EngineGameState.TERMINAL)
            self.show_main_menu()
            self.terminal.print("", 'terminal_green')
            self.terminal.print("[DEBUG] Загрузка пропущена", 'warning_orange')
    
    def quit_game(self):
        """Выходит из игры"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("[СИСТЕМА] Завершение работы...", 'neon_blue')
        self.audio.play_ui_sound('powerup')
        self.audio.fade_out(1000)
        
        # Даём время на затухание звука
        import time
        time.sleep(1)
        
        self.engine.running = False
    
    # ============== ГЛАВНЫЙ ЦИКЛ ==============
    
    def run(self):
        """Запускает игру"""
        # Запускаем boot sequence
        self.boot_sequence.start()
        
        # Модифицируем обработчик событий движка
        original_handle_events = self.engine.handle_events
        
        def custom_handle_events():
            # Сначала базовая обработка
            if not original_handle_events():
                return False
            
            # Затем обработка в зависимости от состояния
            import pygame
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                
                if self.engine.current_state == EngineGameState.BOOT:
                    self.handle_boot_event(event)
                elif self.engine.current_state == EngineGameState.TERMINAL:
                    self.handle_terminal_event(event)
                elif self.engine.current_state == EngineGameState.PLAYING:
                    self.handle_playing_event(event)
            
            return True
        
        # Заменяем обработчик
        self.engine.handle_events = custom_handle_events
        
        # Запускаем основной цикл
        self.engine.run()


def main():
    """Точка входа в программу"""
    try:
        game = Game()
        game.run()
    except KeyboardInterrupt:
        print("\n[GAME] Прервано пользователем")
    except Exception as e:
        print(f"\n[GAME] Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()
    finally:
        print("\n[GAME] Завершение работы")


if __name__ == "__main__":
    main()
