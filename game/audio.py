"""
CYBERPUNK TERMINAL GAME - AUDIO MODULE
=======================================
Модуль 3: Система звуков и музыки

Содержит:
- Генерацию процедурных звуков (beep, static, alarm)
- Управление звуковыми эффектами
- Управление фоновой музыкой/амбиентом
- Контроль громкости
"""

import pygame
import math
import random
import numpy as np
from typing import Dict, Optional


class AudioSystem:
    """
    Система управления звуком в игре
    """
    
    def __init__(self, master_volume: float = 0.7):
        """
        Инициализация аудиосистемы
        
        Args:
            master_volume: Общая громкость (0.0 - 1.0)
        """
        # Проверяем инициализацию pygame.mixer
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        
        self.master_volume = master_volume
        self.sfx_volume = 0.8
        self.music_volume = 0.5
        
        # Хранилище звуковых эффектов
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        
        # Каналы для разных типов звуков
        self.sfx_channel = pygame.mixer.Channel(0)
        self.ambient_channel = pygame.mixer.Channel(1)
        self.ui_channel = pygame.mixer.Channel(2)
        
        # Генерируем процедурные звуки
        self._generate_sounds()
        
        print("[AUDIO] Аудиосистема инициализирована")
    
    def _generate_sounds(self):
        """Генерирует процедурные звуковые эффекты"""
        # Параметры звука
        sample_rate = 44100
        
        # 1. BEEP - короткий высокий сигнал
        self.sounds['beep'] = self._generate_beep(
            frequency=1200,
            duration=0.1,
            sample_rate=sample_rate
        )
        
        # 2. ERROR BEEP - низкий предупреждающий звук
        self.sounds['error'] = self._generate_beep(
            frequency=400,
            duration=0.15,
            sample_rate=sample_rate
        )
        
        # 3. SUCCESS - двойной beep
        self.sounds['success'] = self._generate_multi_beep(
            frequencies=[800, 1000],
            duration=0.08,
            sample_rate=sample_rate
        )
        
        # 4. ALARM - тревожный сигнал
        self.sounds['alarm'] = self._generate_alarm(
            duration=1.0,
            sample_rate=sample_rate
        )
        
        # 5. STATIC - радио помехи
        self.sounds['static'] = self._generate_static(
            duration=2.0,
            sample_rate=sample_rate
        )
        
        # 6. TYPING - звук печати
        self.sounds['typing'] = self._generate_typing(
            duration=0.05,
            sample_rate=sample_rate
        )
        
        # 7. GLITCH - звук глитча
        self.sounds['glitch'] = self._generate_glitch(
            duration=0.2,
            sample_rate=sample_rate
        )
        
        # 8. POWERUP - звук включения системы
        self.sounds['powerup'] = self._generate_powerup(
            duration=0.5,
            sample_rate=sample_rate
        )
        
        # 9. SELECT - звук выбора в меню
        self.sounds['select'] = self._generate_beep(
            frequency=1500,
            duration=0.05,
            sample_rate=sample_rate
        )
        
        # 10. AMBIENT - фоновый гул
        self.sounds['ambient'] = self._generate_ambient(
            duration=10.0,
            sample_rate=sample_rate
        )
        
        print(f"[AUDIO] Сгенерировано {len(self.sounds)} звуковых эффектов")
    
    def _generate_beep(self, frequency: int, duration: float, 
                      sample_rate: int = 44100) -> pygame.mixer.Sound:
        """
        Генерирует простой beep звук
        
        Args:
            frequency: Частота в Гц
            duration: Длительность в секундах
            sample_rate: Частота дискретизации
            
        Returns:
            Звуковой объект
        """
        num_samples = int(duration * sample_rate)
        
        # Генерируем синусоиду
        samples = np.zeros(num_samples, dtype=np.int16)
        for i in range(num_samples):
            t = i / sample_rate
            # Синусоида с затуханием (envelope)
            envelope = 1.0 - (t / duration) ** 2
            samples[i] = int(32767 * 0.3 * envelope * math.sin(2 * math.pi * frequency * t))
        
        # Создаём стерео (дублируем на оба канала)
        stereo = np.column_stack((samples, samples))
        
        return pygame.sndarray.make_sound(stereo)
    
    def _generate_multi_beep(self, frequencies: list, duration: float,
                            sample_rate: int = 44100) -> pygame.mixer.Sound:
        """
        Генерирует последовательность beep'ов
        
        Args:
            frequencies: Список частот
            duration: Длительность каждого beep
            sample_rate: Частота дискретизации
            
        Returns:
            Звуковой объект
        """
        total_duration = duration * len(frequencies)
        num_samples = int(total_duration * sample_rate)
        samples = np.zeros(num_samples, dtype=np.int16)
        
        for idx, freq in enumerate(frequencies):
            start = int(idx * duration * sample_rate)
            end = int((idx + 1) * duration * sample_rate)
            
            for i in range(start, min(end, num_samples)):
                t = (i - start) / sample_rate
                envelope = 1.0 - (t / duration) ** 2
                samples[i] = int(32767 * 0.3 * envelope * math.sin(2 * math.pi * freq * t))
        
        stereo = np.column_stack((samples, samples))
        return pygame.sndarray.make_sound(stereo)
    
    def _generate_alarm(self, duration: float, 
                       sample_rate: int = 44100) -> pygame.mixer.Sound:
        """
        Генерирует тревожный сигнал (чередование двух частот)
        
        Args:
            duration: Длительность в секундах
            sample_rate: Частота дискретизации
            
        Returns:
            Звуковой объект
        """
        num_samples = int(duration * sample_rate)
        samples = np.zeros(num_samples, dtype=np.int16)
        
        # Чередуем между двумя частотами
        freq1, freq2 = 800, 1000
        switch_rate = 10  # Переключений в секунду
        
        for i in range(num_samples):
            t = i / sample_rate
            # Определяем текущую частоту
            current_freq = freq1 if int(t * switch_rate) % 2 == 0 else freq2
            samples[i] = int(32767 * 0.2 * math.sin(2 * math.pi * current_freq * t))
        
        stereo = np.column_stack((samples, samples))
        return pygame.sndarray.make_sound(stereo)
    
    def _generate_static(self, duration: float,
                        sample_rate: int = 44100) -> pygame.mixer.Sound:
        """
        Генерирует радио-помехи (белый шум с модуляцией)
        
        Args:
            duration: Длительность в секундах
            sample_rate: Частота дискретизации
            
        Returns:
            Звуковой объект
        """
        num_samples = int(duration * sample_rate)
        
        # Белый шум
        samples = np.random.randint(-16384, 16384, num_samples, dtype=np.int16)
        
        # Модуляция громкости
        for i in range(num_samples):
            t = i / sample_rate
            modulation = 0.5 + 0.5 * math.sin(2 * math.pi * 5 * t)
            samples[i] = int(samples[i] * modulation)
        
        stereo = np.column_stack((samples, samples))
        return pygame.sndarray.make_sound(stereo)
    
    def _generate_typing(self, duration: float,
                        sample_rate: int = 44100) -> pygame.mixer.Sound:
        """
        Генерирует звук печати на клавиатуре
        
        Args:
            duration: Длительность в секундах
            sample_rate: Частота дискретизации
            
        Returns:
            Звуковой объект
        """
        num_samples = int(duration * sample_rate)
        
        # Короткий шум с резким затуханием
        samples = np.zeros(num_samples, dtype=np.int16)
        for i in range(num_samples):
            t = i / sample_rate
            # Экспоненциальное затухание
            envelope = math.exp(-20 * t)
            # Смесь высоких частот
            noise = random.randint(-8000, 8000)
            samples[i] = int(noise * envelope)
        
        stereo = np.column_stack((samples, samples))
        return pygame.sndarray.make_sound(stereo)
    
    def _generate_glitch(self, duration: float,
                        sample_rate: int = 44100) -> pygame.mixer.Sound:
        """
        Генерирует звук глитча
        
        Args:
            duration: Длительность в секундах
            sample_rate: Частота дискретизации
            
        Returns:
            Звуковой объект
        """
        num_samples = int(duration * sample_rate)
        samples = np.zeros(num_samples, dtype=np.int16)
        
        # Случайные скачки между частотами
        for i in range(num_samples):
            t = i / sample_rate
            # Случайные частоты с искажениями
            freq = random.choice([100, 200, 400, 800, 1600])
            distortion = random.uniform(0.5, 1.5)
            envelope = 1.0 - (t / duration)
            samples[i] = int(32767 * 0.2 * envelope * 
                           math.sin(2 * math.pi * freq * t * distortion))
        
        stereo = np.column_stack((samples, samples))
        return pygame.sndarray.make_sound(stereo)
    
    def _generate_powerup(self, duration: float,
                         sample_rate: int = 44100) -> pygame.mixer.Sound:
        """
        Генерирует звук включения системы (восходящая частота)
        
        Args:
            duration: Длительность в секундах
            sample_rate: Частота дискретизации
            
        Returns:
            Звуковой объект
        """
        num_samples = int(duration * sample_rate)
        samples = np.zeros(num_samples, dtype=np.int16)
        
        start_freq = 200
        end_freq = 1200
        
        for i in range(num_samples):
            t = i / sample_rate
            # Линейное увеличение частоты
            freq = start_freq + (end_freq - start_freq) * (t / duration)
            # Нарастающая громкость
            envelope = (t / duration) ** 0.5
            samples[i] = int(32767 * 0.3 * envelope * math.sin(2 * math.pi * freq * t))
        
        stereo = np.column_stack((samples, samples))
        return pygame.sndarray.make_sound(stereo)
    
    def _generate_ambient(self, duration: float,
                         sample_rate: int = 44100) -> pygame.mixer.Sound:
        """
        Генерирует фоновый амбиент (низкий гул с вариациями)
        
        Args:
            duration: Длительность в секундах
            sample_rate: Частота дискретизации
            
        Returns:
            Звуковой объект
        """
        num_samples = int(duration * sample_rate)
        samples = np.zeros(num_samples, dtype=np.int16)
        
        # Несколько низких частот с медленной модуляцией
        base_freqs = [80, 120, 180]
        
        for i in range(num_samples):
            t = i / sample_rate
            value = 0
            
            for idx, freq in enumerate(base_freqs):
                # Медленная модуляция амплитуды
                mod = 0.5 + 0.5 * math.sin(2 * math.pi * 0.1 * (idx + 1) * t)
                value += math.sin(2 * math.pi * freq * t) * mod
            
            samples[i] = int(32767 * 0.1 * value / len(base_freqs))
        
        stereo = np.column_stack((samples, samples))
        return pygame.sndarray.make_sound(stereo)
    
    def play_sound(self, sound_name: str, volume: Optional[float] = None,
                  loops: int = 0, channel: Optional[pygame.mixer.Channel] = None):
        """
        Проигрывает звуковой эффект
        
        Args:
            sound_name: Имя звука
            volume: Громкость (None = использовать sfx_volume)
            loops: Количество повторений (-1 = бесконечно)
            channel: Конкретный канал (None = автоматический)
        """
        if sound_name not in self.sounds:
            print(f"[AUDIO] Предупреждение: звук '{sound_name}' не найден")
            return
        
        sound = self.sounds[sound_name]
        
        # Устанавливаем громкость
        if volume is None:
            volume = self.sfx_volume
        
        sound.set_volume(volume * self.master_volume)
        
        # Проигрываем
        if channel:
            channel.play(sound, loops=loops)
        else:
            sound.play(loops=loops)
    
    def play_ui_sound(self, sound_name: str):
        """
        Проигрывает UI звук
        
        Args:
            sound_name: Имя звука
        """
        self.play_sound(sound_name, volume=self.sfx_volume * 0.7, 
                       channel=self.ui_channel)
    
    def play_ambient(self, sound_name: str = 'ambient', loops: int = -1):
        """
        Проигрывает фоновый звук
        
        Args:
            sound_name: Имя звука
            loops: Количество повторений (-1 = бесконечно)
        """
        self.play_sound(sound_name, volume=self.music_volume,
                       loops=loops, channel=self.ambient_channel)
    
    def stop_ambient(self):
        """Останавливает фоновый звук"""
        self.ambient_channel.stop()
    
    def stop_all(self):
        """Останавливает все звуки"""
        pygame.mixer.stop()
    
    def set_master_volume(self, volume: float):
        """
        Устанавливает общую громкость
        
        Args:
            volume: Громкость (0.0 - 1.0)
        """
        self.master_volume = max(0.0, min(1.0, volume))
        print(f"[AUDIO] Общая громкость: {self.master_volume:.2f}")
    
    def set_sfx_volume(self, volume: float):
        """
        Устанавливает громкость звуковых эффектов
        
        Args:
            volume: Громкость (0.0 - 1.0)
        """
        self.sfx_volume = max(0.0, min(1.0, volume))
        print(f"[AUDIO] Громкость SFX: {self.sfx_volume:.2f}")
    
    def set_music_volume(self, volume: float):
        """
        Устанавливает громкость музыки/амбиента
        
        Args:
            volume: Громкость (0.0 - 1.0)
        """
        self.music_volume = max(0.0, min(1.0, volume))
        self.ambient_channel.set_volume(self.music_volume * self.master_volume)
        print(f"[AUDIO] Громкость музыки: {self.music_volume:.2f}")
    
    def fade_out(self, duration_ms: int = 1000):
        """
        Плавно затухает все звуки
        
        Args:
            duration_ms: Длительность затухания в миллисекундах
        """
        pygame.mixer.fadeout(duration_ms)


# Глобальный экземпляр аудиосистемы
audio_system: Optional[AudioSystem] = None


def get_audio() -> AudioSystem:
    """Получить глобальный экземпляр аудиосистемы"""
    global audio_system
    if audio_system is None:
        raise RuntimeError("AudioSystem не инициализирована! Вызовите init_audio() сначала.")
    return audio_system


def init_audio(master_volume: float = 0.7) -> AudioSystem:
    """
    Инициализирует глобальный экземпляр аудиосистемы
    
    Args:
        master_volume: Общая громкость
        
    Returns:
        Экземпляр аудиосистемы
    """
    global audio_system
    audio_system = AudioSystem(master_volume)
    return audio_system
