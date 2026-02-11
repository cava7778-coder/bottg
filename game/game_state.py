"""
CYBERPUNK TERMINAL GAME - GAME STATE MODULE
============================================
Модуль 5: Состояние игры и система сохранения

Содержит:
- Класс состояния игры (здоровье, инвентарь, прогресс)
- Систему сохранения/загрузки (JSON)
- Управление флагами сюжета
- Статистику игрока
"""

import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum


class GamePhase(Enum):
    """Фазы игры"""
    INTRO = "intro"
    CHAPTER_1 = "chapter_1"
    CHAPTER_2 = "chapter_2"
    CHAPTER_3 = "chapter_3"
    FINALE = "finale"
    ENDING_GOOD = "ending_good"
    ENDING_BAD = "ending_bad"
    ENDING_NEUTRAL = "ending_neutral"


class PlayerStats:
    """Статистика игрока"""
    
    def __init__(self):
        """Инициализация статистики"""
        self.health: int = 100
        self.max_health: int = 100
        self.energy: int = 100
        self.max_energy: int = 100
        self.armor: int = 50
        self.max_armor: int = 100
        
        # Навыки/характеристики
        self.hacking_skill: int = 1
        self.combat_skill: int = 1
        self.stealth_skill: int = 1
        self.charisma: int = 1
        
        # Ресурсы
        self.credits: int = 100
        self.ammo: int = 30
        self.medkits: int = 2
    
    def take_damage(self, amount: int) -> bool:
        """
        Получить урон
        
        Args:
            amount: Количество урона
            
        Returns:
            True если игрок еще жив
        """
        # Сначала урон по броне
        if self.armor > 0:
            absorbed = min(self.armor, amount // 2)
            self.armor -= absorbed
            amount -= absorbed
        
        # Остальное по здоровью
        self.health -= amount
        self.health = max(0, self.health)
        
        return self.health > 0
    
    def heal(self, amount: int):
        """
        Восстановить здоровье
        
        Args:
            amount: Количество здоровья
        """
        self.health = min(self.max_health, self.health + amount)
    
    def restore_energy(self, amount: int):
        """
        Восстановить энергию
        
        Args:
            amount: Количество энергии
        """
        self.energy = min(self.max_energy, self.energy + amount)
    
    def use_medkit(self) -> bool:
        """
        Использовать аптечку
        
        Returns:
            True если успешно
        """
        if self.medkits > 0 and self.health < self.max_health:
            self.medkits -= 1
            self.heal(50)
            return True
        return False
    
    def is_alive(self) -> bool:
        """Проверяет, жив ли игрок"""
        return self.health > 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Конвертирует в словарь для сохранения"""
        return {
            'health': self.health,
            'max_health': self.max_health,
            'energy': self.energy,
            'max_energy': self.max_energy,
            'armor': self.armor,
            'max_armor': self.max_armor,
            'hacking_skill': self.hacking_skill,
            'combat_skill': self.combat_skill,
            'stealth_skill': self.stealth_skill,
            'charisma': self.charisma,
            'credits': self.credits,
            'ammo': self.ammo,
            'medkits': self.medkits,
        }
    
    def from_dict(self, data: Dict[str, Any]):
        """Загружает из словаря"""
        self.health = data.get('health', 100)
        self.max_health = data.get('max_health', 100)
        self.energy = data.get('energy', 100)
        self.max_energy = data.get('max_energy', 100)
        self.armor = data.get('armor', 50)
        self.max_armor = data.get('max_armor', 100)
        self.hacking_skill = data.get('hacking_skill', 1)
        self.combat_skill = data.get('combat_skill', 1)
        self.stealth_skill = data.get('stealth_skill', 1)
        self.charisma = data.get('charisma', 1)
        self.credits = data.get('credits', 100)
        self.ammo = data.get('ammo', 30)
        self.medkits = data.get('medkits', 2)


class GameState:
    """
    Основной класс состояния игры
    """
    
    def __init__(self):
        """Инициализация состояния игры"""
        # Базовая информация
        self.player_name: str = "Оператор"
        self.current_phase: GamePhase = GamePhase.INTRO
        
        # Статистика игрока
        self.stats: PlayerStats = PlayerStats()
        
        # Инвентарь
        self.inventory: List[str] = []
        
        # Флаги сюжета
        self.story_flags: Dict[str, bool] = {
            'met_contact': False,
            'hacked_terminal': False,
            'found_evidence': False,
            'made_alliance': False,
            'betrayed_contact': False,
            'saved_civilians': False,
            'destroyed_data': False,
            'combat_victory': False,
            'stealth_success': False,
        }
        
        # Счетчики решений
        self.decision_counters: Dict[str, int] = {
            'aggressive': 0,
            'peaceful': 0,
            'stealthy': 0,
            'hacking': 0,
        }
        
        # Посещенные локации
        self.visited_locations: List[str] = []
        
        # Прочитанные сообщения/логи
        self.read_messages: List[str] = []
        
        # Временные метки
        self.game_start_time: str = datetime.now().isoformat()
        self.last_save_time: Optional[str] = None
        self.play_time_seconds: float = 0.0
        
        # Метаданные
        self.save_version: str = "1.0.0"
        self.save_count: int = 0
        
        print("[STATE] Состояние игры инициализировано")
    
    def add_item(self, item: str) -> bool:
        """
        Добавить предмет в инвентарь
        
        Args:
            item: Название предмета
            
        Returns:
            True если успешно добавлен
        """
        if item not in self.inventory:
            self.inventory.append(item)
            print(f"[STATE] Добавлен предмет: {item}")
            return True
        return False
    
    def has_item(self, item: str) -> bool:
        """
        Проверяет наличие предмета
        
        Args:
            item: Название предмета
            
        Returns:
            True если предмет есть
        """
        return item in self.inventory
    
    def remove_item(self, item: str) -> bool:
        """
        Удаляет предмет из инвентаря
        
        Args:
            item: Название предмета
            
        Returns:
            True если успешно удален
        """
        if item in self.inventory:
            self.inventory.remove(item)
            print(f"[STATE] Удален предмет: {item}")
            return True
        return False
    
    def set_flag(self, flag: str, value: bool = True):
        """
        Устанавливает флаг сюжета
        
        Args:
            flag: Имя флага
            value: Значение
        """
        self.story_flags[flag] = value
        print(f"[STATE] Флаг установлен: {flag} = {value}")
    
    def get_flag(self, flag: str) -> bool:
        """
        Получает значение флага
        
        Args:
            flag: Имя флага
            
        Returns:
            Значение флага
        """
        return self.story_flags.get(flag, False)
    
    def increment_decision(self, decision_type: str):
        """
        Увеличивает счетчик решений
        
        Args:
            decision_type: Тип решения
        """
        if decision_type in self.decision_counters:
            self.decision_counters[decision_type] += 1
            print(f"[STATE] Решение зарегистрировано: {decision_type}")
    
    def visit_location(self, location: str):
        """
        Отмечает локацию как посещенную
        
        Args:
            location: Название локации
        """
        if location not in self.visited_locations:
            self.visited_locations.append(location)
            print(f"[STATE] Локация посещена: {location}")
    
    def read_message(self, message_id: str):
        """
        Отмечает сообщение как прочитанное
        
        Args:
            message_id: ID сообщения
        """
        if message_id not in self.read_messages:
            self.read_messages.append(message_id)
    
    def get_dominant_playstyle(self) -> str:
        """
        Определяет доминирующий стиль игры
        
        Returns:
            Название стиля
        """
        if not any(self.decision_counters.values()):
            return "neutral"
        
        return max(self.decision_counters, key=self.decision_counters.get)
    
    def calculate_ending(self) -> GamePhase:
        """
        Вычисляет концовку на основе решений игрока
        
        Returns:
            Фаза концовки
        """
        # Подсчитываем положительные и отрицательные действия
        positive_actions = sum([
            1 for flag in ['saved_civilians', 'made_alliance', 'stealth_success']
            if self.get_flag(flag)
        ])
        
        negative_actions = sum([
            1 for flag in ['betrayed_contact', 'destroyed_data']
            if self.get_flag(flag)
        ])
        
        # Проверяем доминирующий стиль
        playstyle = self.get_dominant_playstyle()
        
        # Логика определения концовки
        if positive_actions >= 2 and self.stats.is_alive():
            return GamePhase.ENDING_GOOD
        elif negative_actions >= 2 or not self.stats.is_alive():
            return GamePhase.ENDING_BAD
        else:
            return GamePhase.ENDING_NEUTRAL
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Конвертирует состояние в словарь для сохранения
        
        Returns:
            Словарь с данными состояния
        """
        return {
            'meta': {
                'version': self.save_version,
                'save_count': self.save_count,
                'game_start_time': self.game_start_time,
                'last_save_time': datetime.now().isoformat(),
                'play_time_seconds': self.play_time_seconds,
            },
            'player': {
                'name': self.player_name,
                'phase': self.current_phase.value,
                'stats': self.stats.to_dict(),
            },
            'progress': {
                'inventory': self.inventory,
                'story_flags': self.story_flags,
                'decision_counters': self.decision_counters,
                'visited_locations': self.visited_locations,
                'read_messages': self.read_messages,
            }
        }
    
    def from_dict(self, data: Dict[str, Any]):
        """
        Загружает состояние из словаря
        
        Args:
            data: Словарь с данными
        """
        # Метаданные
        if 'meta' in data:
            meta = data['meta']
            self.save_version = meta.get('version', '1.0.0')
            self.save_count = meta.get('save_count', 0)
            self.game_start_time = meta.get('game_start_time', datetime.now().isoformat())
            self.last_save_time = meta.get('last_save_time')
            self.play_time_seconds = meta.get('play_time_seconds', 0.0)
        
        # Игрок
        if 'player' in data:
            player = data['player']
            self.player_name = player.get('name', 'Оператор')
            phase_str = player.get('phase', 'intro')
            try:
                self.current_phase = GamePhase(phase_str)
            except ValueError:
                self.current_phase = GamePhase.INTRO
            
            if 'stats' in player:
                self.stats.from_dict(player['stats'])
        
        # Прогресс
        if 'progress' in data:
            progress = data['progress']
            self.inventory = progress.get('inventory', [])
            self.story_flags = progress.get('story_flags', {})
            self.decision_counters = progress.get('decision_counters', {
                'aggressive': 0, 'peaceful': 0, 'stealthy': 0, 'hacking': 0
            })
            self.visited_locations = progress.get('visited_locations', [])
            self.read_messages = progress.get('read_messages', [])
        
        print("[STATE] Состояние загружено из словаря")


class SaveSystem:
    """
    Система сохранения и загрузки игры
    """
    
    def __init__(self, save_dir: str = "saves"):
        """
        Инициализация системы сохранения
        
        Args:
            save_dir: Директория для сохранений
        """
        self.save_dir = save_dir
        
        # Создаём директорию если не существует
        os.makedirs(self.save_dir, exist_ok=True)
        
        print(f"[SAVE] Система сохранения инициализирована: {self.save_dir}")
    
    def get_save_path(self, slot: int = 1) -> str:
        """
        Получить путь к файлу сохранения
        
        Args:
            slot: Номер слота сохранения
            
        Returns:
            Путь к файлу
        """
        return os.path.join(self.save_dir, f"save_slot_{slot}.json")
    
    def save_game(self, game_state: GameState, slot: int = 1) -> bool:
        """
        Сохраняет игру
        
        Args:
            game_state: Состояние игры
            slot: Номер слота
            
        Returns:
            True если успешно
        """
        try:
            save_path = self.get_save_path(slot)
            
            # Увеличиваем счетчик сохранений
            game_state.save_count += 1
            
            # Конвертируем в словарь
            save_data = game_state.to_dict()
            
            # Записываем в файл
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            print(f"[SAVE] Игра сохранена в слот {slot}")
            return True
            
        except Exception as e:
            print(f"[SAVE] Ошибка сохранения: {e}")
            return False
    
    def load_game(self, game_state: GameState, slot: int = 1) -> bool:
        """
        Загружает игру
        
        Args:
            game_state: Состояние игры для загрузки
            slot: Номер слота
            
        Returns:
            True если успешно
        """
        try:
            save_path = self.get_save_path(slot)
            
            if not os.path.exists(save_path):
                print(f"[SAVE] Сохранение в слоте {slot} не найдено")
                return False
            
            # Читаем файл
            with open(save_path, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            # Загружаем в состояние
            game_state.from_dict(save_data)
            
            print(f"[SAVE] Игра загружена из слота {slot}")
            return True
            
        except Exception as e:
            print(f"[SAVE] Ошибка загрузки: {e}")
            return False
    
    def save_exists(self, slot: int = 1) -> bool:
        """
        Проверяет существование сохранения
        
        Args:
            slot: Номер слота
            
        Returns:
            True если сохранение существует
        """
        return os.path.exists(self.get_save_path(slot))
    
    def get_save_info(self, slot: int = 1) -> Optional[Dict[str, Any]]:
        """
        Получает информацию о сохранении
        
        Args:
            slot: Номер слота
            
        Returns:
            Информация о сохранении или None
        """
        try:
            save_path = self.get_save_path(slot)
            
            if not os.path.exists(save_path):
                return None
            
            with open(save_path, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            # Извлекаем основную информацию
            meta = save_data.get('meta', {})
            player = save_data.get('player', {})
            stats = player.get('stats', {})
            
            return {
                'slot': slot,
                'player_name': player.get('name', 'Неизвестно'),
                'phase': player.get('phase', 'unknown'),
                'health': stats.get('health', 0),
                'level': stats.get('level', 1),
                'save_time': meta.get('last_save_time', 'Неизвестно'),
                'play_time': meta.get('play_time_seconds', 0),
            }
            
        except Exception as e:
            print(f"[SAVE] Ошибка чтения информации о сохранении: {e}")
            return None
    
    def delete_save(self, slot: int = 1) -> bool:
        """
        Удаляет сохранение
        
        Args:
            slot: Номер слота
            
        Returns:
            True если успешно
        """
        try:
            save_path = self.get_save_path(slot)
            
            if os.path.exists(save_path):
                os.remove(save_path)
                print(f"[SAVE] Сохранение в слоте {slot} удалено")
                return True
            
            return False
            
        except Exception as e:
            print(f"[SAVE] Ошибка удаления сохранения: {e}")
            return False


# Глобальный экземпляр состояния игры
game_state: Optional[GameState] = None
save_system: Optional[SaveSystem] = None


def get_game_state() -> GameState:
    """Получить глобальное состояние игры"""
    global game_state
    if game_state is None:
        game_state = GameState()
    return game_state


def get_save_system() -> SaveSystem:
    """Получить глобальную систему сохранения"""
    global save_system
    if save_system is None:
        save_system = SaveSystem()
    return save_system


def init_game_state() -> GameState:
    """Инициализирует новое состояние игры"""
    global game_state
    game_state = GameState()
    return game_state
