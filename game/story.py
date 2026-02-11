"""
CYBERPUNK TERMINAL GAME - STORY MODULE
=======================================
Модуль 8: Сюжет и диалоги

Содержит:
- Сценарии и диалоги
- Систему выборов
- Сюжетные события
- Концовки
"""

import random
from typing import List, Dict, Callable, Optional
from dataclasses import dataclass


@dataclass
class Choice:
    """Выбор в диалоге/событии"""
    text: str
    callback: Callable
    requirement: Optional[Callable] = None  # Функция проверки доступности
    consequence: Optional[str] = None  # Описание последствий


@dataclass
class StoryEvent:
    """Сюжетное событие"""
    title: str
    description: List[str]
    choices: List[Choice]
    on_enter: Optional[Callable] = None


class Story:
    """
    Основной класс управления сюжетом
    """
    
    def __init__(self, game_state, terminal, audio, hud):
        """
        Инициализация сюжета
        
        Args:
            game_state: Состояние игры
            terminal: Терминал
            audio: Аудиосистема
            hud: HUD
        """
        self.game_state = game_state
        self.terminal = terminal
        self.audio = audio
        self.hud = hud
        
        # События
        self.events: Dict[str, StoryEvent] = {}
        self.current_event: Optional[str] = None
        
        # Инициализируем сюжетные события
        self._create_story_events()
        
        print("[STORY] Сюжетная система инициализирована")
    
    def _create_story_events(self):
        """Создаёт все сюжетные события"""
        
        # ============== ВВЕДЕНИЕ ==============
        self.events['intro'] = StoryEvent(
            title="◢ ПРОБУЖДЕНИЕ ◣",
            description=[
                "",
                "Системы шлема медленно активируются.",
                "Последнее что вы помните - яркую вспышку и звук взрыва.",
                "Ваша команда... где они?",
                "",
                "Экстренное сообщение мигает на дисплее:",
                "[!] КРИТИЧЕСКАЯ СИТУАЦИЯ",
                "[!] СВЯЗЬ С БАЗОЙ ПОТЕРЯНА",
                "[!] ОБНАРУЖЕНА ВРАЖДЕБНАЯ АКТИВНОСТЬ",
                "",
            ],
            choices=[
                Choice(
                    "Проверить систему диагностики",
                    lambda: self.choice_check_systems()
                ),
                Choice(
                    "Попытаться связаться с базой",
                    lambda: self.choice_contact_base()
                ),
                Choice(
                    "Оценить окружающую обстановку",
                    lambda: self.choice_assess_situation()
                ),
            ]
        )
        
        # ============== ГЛАВА 1: КОНТАКТ ==============
        self.events['chapter1_start'] = StoryEvent(
            title="◢ ГЛАВА 1: КОНТАКТ ◣",
            description=[
                "",
                "Спустя несколько часов вам удаётся стабилизировать системы.",
                "Внезапно, зашифрованное сообщение появляется на экране:",
                "",
                "[НЕИЗВЕСТНЫЙ]: Оператор, вы меня слышите?",
                "[НЕИЗВЕСТНЫЙ]: Я знаю что произошло с вашей командой.",
                "[НЕИЗВЕСТНЫЙ]: Встретимся в старом складе на окраине сектора C-7.",
                "[НЕИЗВЕСТНЫЙ]: Приходите один. Никому не доверяйте.",
                "",
                "Координаты загружены в навигационную систему.",
                "",
            ],
            choices=[
                Choice(
                    "Отправиться на встречу",
                    lambda: self.choice_go_to_meeting(),
                    consequence="Узнать правду, но рискнуть попасть в ловушку"
                ),
                Choice(
                    "Попытаться отследить источник сообщения",
                    lambda: self.choice_trace_signal(),
                    requirement=lambda: self.game_state.stats.hacking_skill >= 2,
                    consequence="Получить дополнительную информацию"
                ),
                Choice(
                    "Игнорировать сообщение и искать команду самостоятельно",
                    lambda: self.choice_search_alone(),
                    consequence="Действовать независимо, но без подсказок"
                ),
            ]
        )
        
        # ============== ГЛАВА 2: ВЫБОР ПУТИ ==============
        self.events['chapter2_warehouse'] = StoryEvent(
            title="◢ ГЛАВА 2: СКЛАД ◣",
            description=[
                "",
                "Старый склад погружен во мрак.",
                "Только красные аварийные огни мигают в темноте.",
                "Ваши сенсоры обнаруживают движение внутри.",
                "",
                "Перед вами три возможных входа:",
                "- Главный вход (заблокирован электронным замком)",
                "- Вентиляционная шахта на крыше",
                "- Боковая дверь (охраняется)",
                "",
            ],
            choices=[
                Choice(
                    "Взломать электронный замок (Hacking)",
                    lambda: self.choice_hack_door(),
                    requirement=lambda: self.game_state.stats.hacking_skill >= 1,
                    consequence="Тихое проникновение, но может сработать сигнализация"
                ),
                Choice(
                    "Пробраться через вентиляцию (Stealth)",
                    lambda: self.choice_stealth_entry(),
                    requirement=lambda: self.game_state.stats.stealth_skill >= 1,
                    consequence="Незаметно, но можно застрять"
                ),
                Choice(
                    "Атаковать охрану у боковой двери (Combat)",
                    lambda: self.choice_combat_entry(),
                    requirement=lambda: self.game_state.stats.combat_skill >= 1,
                    consequence="Быстро, но поднимет тревогу"
                ),
            ]
        )
        
        # ============== ГЛАВА 3: РАСКРЫТИЕ ==============
        self.events['chapter3_revelation'] = StoryEvent(
            title="◢ ГЛАВА 3: ПРАВДА ◣",
            description=[
                "",
                "Внутри склада вы находите своего информатора.",
                "Это... один из членов вашей команды, которого вы считали мёртвым.",
                "",
                "[ИНФОРМАТОР]: Прости, что пришлось так поступить.",
                "[ИНФОРМАТОР]: Всё было ложью. Миссия, база, всё.",
                "[ИНФОРМАТОР]: Корпорация использует нас как пешек.",
                "[ИНФОРМАТОР]: У меня есть данные, которые могут всё изменить.",
                "",
                "Он протягивает вам чип с данными.",
                "",
                "[ИНФОРМАТОР]: Ты можешь обнародовать это и уничтожить корпорацию.",
                "[ИНФОРМАТОР]: Или продать данные и стать богатым.",
                "[ИНФОРМАТОР]: Или вернуть их корпорации и получить прощение.",
                "",
            ],
            choices=[
                Choice(
                    "Обнародовать данные (Героический выбор)",
                    lambda: self.choice_expose_corp(),
                    consequence="Разрушить корпорацию, но стать врагом системы"
                ),
                Choice(
                    "Продать данные на чёрном рынке",
                    lambda: self.choice_sell_data(),
                    consequence="Разбогатеть, но предать идеалы"
                ),
                Choice(
                    "Вернуть данные корпорации",
                    lambda: self.choice_return_data(),
                    consequence="Получить прощение, но стать соучастником"
                ),
                Choice(
                    "Уничтожить данные и уйти",
                    lambda: self.choice_destroy_data(),
                    consequence="Начать новую жизнь, но ничего не изменить"
                ),
            ]
        )
        
        # ============== КОНЦОВКИ ==============
        self.events['ending_good'] = StoryEvent(
            title="◢ КОНЦОВКА: СВОБОДА ◣",
            description=[
                "",
                "Данные обнародованы.",
                "Через несколько дней корпорация рушится под весом скандала.",
                "Тысячи людей освобождены из корпоративного рабства.",
                "",
                "Вас объявляют героем сопротивления.",
                "Но вы знаете правду - вы просто сделали то, что было нужно.",
                "",
                "Впереди долгий путь восстановления.",
                "Но теперь у мира есть шанс.",
                "",
                "=== МИССИЯ ЗАВЕРШЕНА: ХОРОШАЯ КОНЦОВКА ===",
                "",
            ],
            choices=[
                Choice(
                    "Завершить игру",
                    lambda: self.end_game()
                ),
            ]
        )
        
        self.events['ending_bad'] = StoryEvent(
            title="◢ КОНЦОВКА: ПАДЕНИЕ ◣",
            description=[
                "",
                "Корпорация находит вас.",
                "Предательство не забывается и не прощается.",
                "",
                "Последнее что вы видите - красный прицел на дисплее шлема.",
                "Системы отключаются одна за другой.",
                "",
                "Ваше имя стирается из всех записей.",
                "Как будто вас никогда не существовало.",
                "",
                "=== МИССИЯ ПРОВАЛЕНА: ПЛОХАЯ КОНЦОВКА ===",
                "",
            ],
            choices=[
                Choice(
                    "Завершить игру",
                    lambda: self.end_game()
                ),
            ]
        )
        
        self.events['ending_neutral'] = StoryEvent(
            title="◢ КОНЦОВКА: ПОБЕГ ◣",
            description=[
                "",
                "Вы исчезаете.",
                "Новое имя, новая жизнь где-то на окраинах.",
                "",
                "Корпорация продолжает существовать.",
                "Система не изменилась.",
                "Но вы живы.",
                "",
                "Иногда вы думаете о том, что могло быть иначе.",
                "Но прошлого не вернуть.",
                "",
                "=== МИССИЯ ЗАВЕРШЕНА: НЕЙТРАЛЬНАЯ КОНЦОВКА ===",
                "",
            ],
            choices=[
                Choice(
                    "Завершить игру",
                    lambda: self.end_game()
                ),
            ]
        )
    
    def start_event(self, event_id: str):
        """
        Запускает событие
        
        Args:
            event_id: ID события
        """
        if event_id not in self.events:
            print(f"[STORY] Предупреждение: событие '{event_id}' не найдено")
            return
        
        self.current_event = event_id
        event = self.events[event_id]
        
        # Вызываем обработчик входа
        if event.on_enter:
            event.on_enter()
        
        # Выводим событие
        self.terminal.clear()
        self.terminal.print(event.title, 'neon_blue')
        self.terminal.print_lines(event.description, 'terminal_green')
        
        # Показываем выборы
        menu_options = []
        for i, choice in enumerate(event.choices):
            # Проверяем требования
            enabled = True
            if choice.requirement and not choice.requirement():
                enabled = False
            
            description = choice.consequence if choice.consequence else ""
            menu_options.append(
                type('MenuOption', (), {
                    'text': choice.text,
                    'callback': choice.callback,
                    'enabled': enabled,
                    'description': description
                })()
            )
        
        self.terminal.show_menu("Выберите действие:", menu_options)
        self.audio.play_ui_sound('beep')
        
        print(f"[STORY] Запущено событие: {event_id}")
    
    # ============== ОБРАБОТЧИКИ ВЫБОРОВ ==============
    
    def choice_check_systems(self):
        """Выбор: проверить системы"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("[ДИАГНОСТИКА] Запуск полной проверки систем...", 'neon_blue')
        self.terminal.print("")
        self.terminal.print("Здоровье: 70/100 [ВНИМАНИЕ]", 'warning_orange')
        self.terminal.print("Броня: 30/100 [ПОВРЕЖДЕНА]", 'warning_orange')
        self.terminal.print("Энергия: 85/100 [ОК]", 'terminal_green')
        self.terminal.print("")
        self.terminal.print("Обнаружены повреждения системы жизнеобеспечения.", 'warning_orange')
        self.terminal.print("Рекомендуется медицинская помощь.", 'warning_orange')
        
        self.game_state.stats.health = 70
        self.game_state.stats.armor = 30
        self.game_state.increment_decision('hacking')
        
        self.continue_story('chapter1_start')
    
    def choice_contact_base(self):
        """Выбор: связаться с базой"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("[СВЯЗЬ] Попытка связи с базой...", 'neon_blue')
        self.audio.play_sound('static', volume=0.3, loops=0)
        self.terminal.print("")
        self.terminal.print("...", 'terminal_green')
        self.terminal.print("Связь не установлена.", 'error_red')
        self.terminal.print("Обнаружены сильные помехи.", 'warning_orange')
        self.terminal.print("Возможна активная блокировка сигнала.", 'warning_orange')
        
        self.game_state.increment_decision('hacking')
        self.continue_story('chapter1_start')
    
    def choice_assess_situation(self):
        """Выбор: оценить ситуацию"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("[СКАНИРОВАНИЕ] Анализ окружения...", 'neon_blue')
        self.terminal.print("")
        self.terminal.print("Локация: Руины промышленного сектора D-9", 'terminal_green')
        self.terminal.print("Время: 03:47", 'terminal_green')
        self.terminal.print("Температура: -5°C", 'terminal_green')
        self.terminal.print("")
        self.terminal.print("Обнаружены следы недавнего боя.", 'warning_orange')
        self.terminal.print("Сигналы жизни команды не обнаружены.", 'error_red')
        
        self.game_state.increment_decision('stealthy')
        self.game_state.visit_location('ruins_d9')
        self.continue_story('chapter1_start')
    
    def choice_go_to_meeting(self):
        """Выбор: идти на встречу"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("Вы решаете рискнуть и отправиться на встречу.", 'terminal_green')
        self.terminal.print("Навигация активирована. Расчетное время прибытия: 15 минут.", 'neon_blue')
        
        self.game_state.set_flag('met_contact', True)
        self.game_state.increment_decision('peaceful')
        self.game_state.visit_location('warehouse_c7')
        self.continue_story('chapter2_warehouse')
    
    def choice_trace_signal(self):
        """Выбор: отследить сигнал"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("[ВЗЛОМ] Трассировка источника сигнала...", 'neon_blue')
        self.audio.play_ui_sound('typing')
        self.terminal.print("")
        self.terminal.print("Сигнал исходит из старого корпоративного узла связи.", 'terminal_green')
        self.terminal.print("Обнаружены следы шифрования военного уровня.", 'warning_orange')
        self.terminal.print("Отправитель определенно знает что делает.", 'terminal_green')
        
        self.game_state.set_flag('hacked_terminal', True)
        self.game_state.increment_decision('hacking')
        self.game_state.stats.hacking_skill += 1
        self.hud.add_notification("Навык взлома повышен!", 3.0, 'neon_blue')
        self.continue_story('chapter2_warehouse')
    
    def choice_search_alone(self):
        """Выбор: искать самостоятельно"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("Вы решаете не доверять неизвестному.", 'terminal_green')
        self.terminal.print("Начинаете самостоятельный поиск следов команды...", 'terminal_green')
        self.terminal.print("")
        self.terminal.print("После долгих поисков находите зацепку.", 'terminal_green')
        self.terminal.print("След ведет к старому складу...", 'terminal_green')
        
        self.game_state.increment_decision('stealthy')
        self.continue_story('chapter2_warehouse')
    
    def choice_hack_door(self):
        """Выбор: взломать дверь"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("[ВЗЛОМ] Подключение к системе безопасности...", 'neon_blue')
        self.audio.play_ui_sound('typing')
        self.terminal.print("")
        
        if random.random() < 0.7:
            self.terminal.print("Взлом успешен! Замок деактивирован.", 'terminal_green')
            self.terminal.print("Проникновение незамеченное.", 'terminal_green')
            self.game_state.set_flag('stealth_success', True)
        else:
            self.terminal.print("Сработала сигнализация!", 'error_red')
            self.audio.play_sound('alarm', loops=0)
            self.terminal.print("Противник предупрежден о вашем присутствии.", 'warning_orange')
        
        self.game_state.increment_decision('hacking')
        self.continue_story('chapter3_revelation')
    
    def choice_stealth_entry(self):
        """Выбор: проникнуть через вентиляцию"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("Вы пробираетесь через вентиляционную систему.", 'terminal_green')
        self.terminal.print("Движение медленное но незаметное.", 'terminal_green')
        self.terminal.print("")
        self.terminal.print("Успешно достигаете внутренних помещений.", 'terminal_green')
        
        self.game_state.set_flag('stealth_success', True)
        self.game_state.increment_decision('stealthy')
        self.game_state.stats.stealth_skill += 1
        self.hud.add_notification("Навык скрытности повышен!", 3.0, 'neon_blue')
        self.continue_story('chapter3_revelation')
    
    def choice_combat_entry(self):
        """Выбор: атаковать"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("[БОЕВОЙ РЕЖИМ] Инициирование атаки...", 'error_red')
        self.audio.play_ui_sound('alarm')
        self.terminal.print("")
        self.terminal.print("Охрана быстро нейтрализована.", 'terminal_green')
        self.terminal.print("Но тревога поднята.", 'warning_orange')
        self.terminal.print("Время ограничено.", 'warning_orange')
        
        self.game_state.set_flag('combat_victory', True)
        self.game_state.increment_decision('aggressive')
        self.game_state.stats.combat_skill += 1
        self.game_state.stats.ammo -= 10
        self.hud.add_notification("Навык боя повышен!", 3.0, 'neon_blue')
        self.continue_story('chapter3_revelation')
    
    def choice_expose_corp(self):
        """Выбор: обнародовать данные"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("Вы передаете данные в публичный доступ.", 'terminal_green')
        self.terminal.print("Начинается цепная реакция...", 'neon_blue')
        
        self.game_state.set_flag('saved_civilians', True)
        self.game_state.increment_decision('peaceful')
        self.game_state.current_phase = self.game_state.calculate_ending()
        self.continue_story('ending_good')
    
    def choice_sell_data(self):
        """Выбор: продать данные"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("Вы связываетесь с покупателями на черном рынке.", 'terminal_green')
        self.terminal.print("Сделка завершена. Кредиты переведены.", 'neon_blue')
        
        self.game_state.stats.credits += 10000
        self.game_state.increment_decision('aggressive')
        self.game_state.current_phase = self.game_state.calculate_ending()
        self.continue_story('ending_neutral')
    
    def choice_return_data(self):
        """Выбор: вернуть данные"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("Вы связываетесь с корпорацией.", 'terminal_green')
        self.terminal.print("Они 'благодарят' вас...", 'error_red')
        
        self.game_state.set_flag('betrayed_contact', True)
        self.game_state.increment_decision('aggressive')
        self.game_state.current_phase = self.game_state.calculate_ending()
        self.continue_story('ending_bad')
    
    def choice_destroy_data(self):
        """Выбор: уничтожить данные"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("Вы уничтожаете чип с данными.", 'terminal_green')
        self.terminal.print("Прошлое остается в прошлом.", 'terminal_green')
        
        self.game_state.set_flag('destroyed_data', True)
        self.game_state.increment_decision('stealthy')
        self.game_state.current_phase = self.game_state.calculate_ending()
        self.continue_story('ending_neutral')
    
    def continue_story(self, next_event: str, delay: float = 3.0):
        """
        Продолжает сюжет через заданное время
        
        Args:
            next_event: ID следующего события
            delay: Задержка в секундах
        """
        # В реальной реализации здесь был бы таймер
        # Для упрощения переходим сразу
        import time
        time.sleep(1)  # Короткая пауза
        self.start_event(next_event)
    
    def end_game(self):
        """Завершает игру"""
        self.terminal.print("", 'terminal_green')
        self.terminal.print("Спасибо за игру!", 'neon_blue')
        self.terminal.print("", 'terminal_green')
        
        # Показываем статистику
        self.show_statistics()
        
        # Возвращаемся в главное меню
        self.terminal.print("", 'terminal_green')
        self.terminal.print("Введите 'quit' для выхода или 'menu' для главного меню", 'terminal_green_dim')
    
    def show_statistics(self):
        """Показывает статистику прохождения"""
        self.terminal.print("═══ СТАТИСТИКА ПРОХОЖДЕНИЯ ═══", 'neon_blue')
        self.terminal.print("", 'terminal_green')
        
        # Стиль игры
        playstyle = self.game_state.get_dominant_playstyle()
        playstyle_names = {
            'aggressive': 'Агрессивный',
            'peaceful': 'Мирный',
            'stealthy': 'Скрытный',
            'hacking': 'Хакер'
        }
        self.terminal.print(f"Стиль игры: {playstyle_names.get(playstyle, 'Смешанный')}", 'terminal_green')
        
        # Решения
        self.terminal.print(f"Агрессивных решений: {self.game_state.decision_counters['aggressive']}", 'terminal_green')
        self.terminal.print(f"Мирных решений: {self.game_state.decision_counters['peaceful']}", 'terminal_green')
        self.terminal.print(f"Скрытных решений: {self.game_state.decision_counters['stealthy']}", 'terminal_green')
        self.terminal.print(f"Взломов: {self.game_state.decision_counters['hacking']}", 'terminal_green')
        
        # Флаги
        self.terminal.print("", 'terminal_green')
        flags_reached = sum(1 for flag in self.game_state.story_flags.values() if flag)
        self.terminal.print(f"Достижений: {flags_reached}/{len(self.game_state.story_flags)}", 'terminal_green')
