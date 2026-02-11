import pygame
import random
import sys
import math
from dataclasses import dataclass
from typing import List, Tuple

# Initialize Pygame
pygame.init()

# Colors - only green and red
GREEN = (0, 255, 0)
DARK_GREEN = (0, 128, 0)
RED = (255, 0, 0)
DARK_RED = (128, 0, 0)
BLACK = (0, 0, 0)

# Screen setup
SCREEN_INFO = pygame.display.Info()
SCREEN_WIDTH = SCREEN_INFO.current_w
SCREEN_HEIGHT = SCREEN_INFO.current_h

@dataclass
class ConsoleWindow:
    x: int
    y: int
    width: int
    height: int
    lines: List[str]
    current_line: int = 0
    char_index: int = 0
    delay: int = 0
    line_delay: int = 0
    completed: bool = False
    color: Tuple[int, int, int] = GREEN

class GlitchEffect:
    def __init__(self, screen):
        self.screen = screen
        self.glitch_intensity = 0
        self.chromatic_offset = 0
        
    def apply_glitch(self, surface, intensity=1.0):
        """Apply glitch effects to surface"""
        if random.random() < 0.1 * intensity:
            # Horizontal line displacement
            for _ in range(random.randint(1, 3)):
                y = random.randint(0, surface.get_height() - 20)
                height = random.randint(2, 10)
                offset = random.randint(-15, 15)
                rect = pygame.Rect(0, y, surface.get_width(), height)
                section = surface.subsurface(rect).copy()
                surface.blit(section, (offset, y))
        
        if random.random() < 0.05 * intensity:
            # Vertical lines (scan lines)
            for _ in range(random.randint(5, 15)):
                x = random.randint(0, surface.get_width())
                color = GREEN if random.random() > 0.5 else RED
                alpha = random.randint(30, 100)
                s = pygame.Surface((2, surface.get_height()))
                s.set_alpha(alpha)
                s.fill(color)
                surface.blit(s, (x, 0))
        
        return surface
    
    def add_noise(self, surface, intensity=0.1):
        """Add pixel noise"""
        width, height = surface.get_size()
        noise_surface = pygame.Surface((width, height))
        noise_surface.set_alpha(int(30 * intensity))
        
        for _ in range(int(width * height * intensity * 0.01)):
            x = random.randint(0, width - 1)
            y = random.randint(0, height - 1)
            color = random.choice([GREEN, RED, DARK_GREEN, DARK_RED])
            noise_surface.set_at((x, y), color)
        
        surface.blit(noise_surface, (0, 0))
        return surface

class Game:
    def __init__(self):
        # Create fullscreen borderless window
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.NOFRAME)
        pygame.display.set_caption("SYSTEM RECOVERY")
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "boot"  # boot, warnings, gameplay
        
        # Fonts
        self.font_small = pygame.font.Font(None, 24)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_large = pygame.font.Font(None, 48)
        
        # Glitch effect
        self.glitch = GlitchEffect(self.screen)
        self.screen_shake_x = 0
        self.screen_shake_y = 0
        
        # Boot sequence
        self.consoles = []
        self.create_boot_consoles()
        self.boot_complete = False
        self.warning_stage = 0
        self.warning_dialogs = []
        self.create_warning_dialogs()
        
        # Gameplay
        self.player_x = 100
        self.player_y = SCREEN_HEIGHT - 200
        self.player_vel_y = 0
        self.player_on_ground = False
        
        # Environment
        self.containers = []
        self.trash_items = []
        self.create_environment()
        
    def create_boot_consoles(self):
        """Create multiple console windows with boot text"""
        console_texts = [
            [
                ">> SYSTEM INITIALIZATION...",
                ">> Подгрузка систем......",
                ">> [████████████████] 100%",
                ">> STATUS: DONE",
                "",
                ">> Оценка состояния системы......",
                ">> [████████████████] 100%", 
                ">> STATUS: DONE",
                "",
                ">> CRITICAL: Обнаружены множественные сбои",
                ">> Попытка переподключить модули.....",
                ">> ERROR: CONNECTION FAILED",
            ],
            [
                ">> DIAGNOSTIC MODULE ACTIVE",
                ">> Прочность организма: 43%",
                ">> CRITICAL WARNING",
                "",
                ">> Определение наилучшего решения...",
                ">> Анализ повреждений......",
                ">> STATUS: COMPLETE",
            ],
            [
                ">> MODULE STATUS CHECK",
                ">> Модуль связи: NO SIGNAL",
                ">> Модуль зрения: DAMAGED",
                ">> Тактильный отклик: NO SIGNAL",
                ">> Нейронная сеть: 43% INTEGRITY",
                "",
                ">> RECOMMENDATION: EMERGENCY BACKUP",
            ],
            [
                ">> MEMORY DIAGNOSTIC",
                ">> Сканирование секторов......",
                ">> Обнаружено повреждений: 847",
                ">> Критических ошибок: 234",
                ">> Доступная память: 43%",
                "",
                ">> WARNING: UNSTABLE SYSTEM",
            ],
            [
                ">> SYSTEM CORE STATUS",
                ">> /////////// ERROR ///////////",
                ">> Критическое повреждение ядра",
                ">> Время до отказа: UNKNOWN",
                ">> Резервное копирование: REQUIRED",
                ">> //////////////////////////////",
            ]
        ]
        
        for i in range(5):
            w = random.randint(400, 600)
            h = random.randint(250, 400)
            x = random.randint(50, SCREEN_WIDTH - w - 50)
            y = random.randint(50, SCREEN_HEIGHT - h - 50)
            
            console = ConsoleWindow(
                x=x, y=y, width=w, height=h,
                lines=console_texts[i],
                color=GREEN if i % 2 == 0 else RED
            )
            self.consoles.append(console)
    
    def create_warning_dialogs(self):
        """Create warning dialog boxes"""
        self.warning_dialogs = [
            {
                "title": "CRITICAL WARNING",
                "text": [
                    "Необходимо выгрузить сознание",
                    "на резервный носитель",
                    "",
                    "Недостаточно памяти",
                    "Полная развертка невозможна",
                    "",
                    "Выгрузить упрощенную конфигурацию?",
                    "",
                    "[Y] ДА    [N] НЕТ"
                ],
                "answered": False
            },
            {
                "title": "WARNING: DATA LOSS",
                "text": [
                    "ВНИМАНИЕ!",
                    "",
                    "Файлы хранящиеся на резервном",
                    "хранилище будут УНИЧТОЖЕНЫ",
                    "",
                    "Вы согласны продолжить?",
                    "",
                    "[Y] ДА    [N] НЕТ"
                ],
                "answered": False
            }
        ]
    
    def create_environment(self):
        """Create game environment"""
        # Container with trash
        self.containers.append({
            "x": 50,
            "y": SCREEN_HEIGHT - 250,
            "width": 300,
            "height": 200
        })
        
        # Trash items inside container
        for _ in range(15):
            self.trash_items.append({
                "x": random.randint(60, 330),
                "y": random.randint(SCREEN_HEIGHT - 240, SCREEN_HEIGHT - 60),
                "size": random.randint(5, 15),
                "shape": random.choice(["rect", "triangle", "cross"])
            })
        
        # Platforms
        self.platforms = [
            {"x": 0, "y": SCREEN_HEIGHT - 50, "width": SCREEN_WIDTH, "height": 50},
            {"x": 400, "y": SCREEN_HEIGHT - 150, "width": 200, "height": 20},
            {"x": 700, "y": SCREEN_HEIGHT - 250, "width": 200, "height": 20},
            {"x": 1000, "y": SCREEN_HEIGHT - 350, "width": 200, "height": 20},
        ]
        
        # Background geometric shapes
        self.bg_shapes = []
        for _ in range(20):
            self.bg_shapes.append({
                "x": random.randint(0, SCREEN_WIDTH),
                "y": random.randint(0, SCREEN_HEIGHT - 400),
                "size": random.randint(30, 100),
                "rotation": random.randint(0, 360),
                "shape": random.choice(["rect", "triangle", "lines"])
            })
    
    def update_console(self, console: ConsoleWindow, dt: float):
        """Update console text animation"""
        if console.completed:
            return
        
        console.delay += dt
        if console.delay < 0.03:  # Character delay
            return
        
        console.delay = 0
        
        if console.current_line < len(console.lines):
            line = console.lines[console.current_line]
            if console.char_index < len(line):
                console.char_index += 1
            else:
                console.line_delay += dt
                if console.line_delay > 0.2:  # Line delay
                    console.line_delay = 0
                    console.current_line += 1
                    console.char_index = 0
        else:
            console.completed = True
    
    def draw_console(self, console: ConsoleWindow):
        """Draw a console window with glitch effect"""
        # Border with glitch
        border_offset = random.randint(-2, 2) if random.random() < 0.1 else 0
        pygame.draw.rect(self.screen, console.color, 
                        (console.x + border_offset, console.y, console.width, console.height), 2)
        
        # Title bar
        pygame.draw.rect(self.screen, console.color,
                        (console.x, console.y, console.width, 30))
        title = "SYSTEM_DIAGNOSTIC.exe" if console.color == GREEN else "ERROR_LOG.exe"
        title_surf = self.font_small.render(title, True, BLACK)
        self.screen.blit(title_surf, (console.x + 5, console.y + 5))
        
        # Console text
        y_offset = console.y + 40
        for i in range(min(console.current_line + 1, len(console.lines))):
            line = console.lines[i]
            if i == console.current_line:
                line = line[:console.char_index]
            
            # Add cursor on current line
            if i == console.current_line and not console.completed:
                line += "█"
            
            # Glitch effect on text
            color = console.color
            if random.random() < 0.05:
                color = RED if console.color == GREEN else GREEN
            
            text_surf = self.font_small.render(line, True, color)
            x_glitch = random.randint(-3, 3) if random.random() < 0.05 else 0
            self.screen.blit(text_surf, (console.x + 10 + x_glitch, y_offset))
            y_offset += 25
            
            if y_offset > console.y + console.height - 20:
                break
    
    def draw_warning_dialog(self, dialog: dict, index: int):
        """Draw warning dialog box"""
        width = 600
        height = 400
        x = SCREEN_WIDTH // 2 - width // 2
        y = SCREEN_HEIGHT // 2 - height // 2 + (index * 50)
        
        # Glitch the position slightly
        if random.random() < 0.1:
            x += random.randint(-5, 5)
            y += random.randint(-5, 5)
        
        # Background
        pygame.draw.rect(self.screen, BLACK, (x, y, width, height))
        
        # Border - alternating colors
        border_color = RED if index % 2 == 0 else GREEN
        pygame.draw.rect(self.screen, border_color, (x, y, width, height), 3)
        
        # Title bar
        pygame.draw.rect(self.screen, border_color, (x, y, width, 50))
        title_surf = self.font_medium.render(dialog["title"], True, BLACK)
        self.screen.blit(title_surf, (x + 20, y + 10))
        
        # Content
        y_offset = y + 80
        for line in dialog["text"]:
            text_color = RED if "УНИЧТОЖЕНЫ" in line or "ВНИМАНИЕ" in line else GREEN
            text_surf = self.font_medium.render(line, True, text_color)
            
            # Center align
            text_x = x + width // 2 - text_surf.get_width() // 2
            self.screen.blit(text_surf, (text_x, y_offset))
            y_offset += 35
    
    def draw_player(self):
        """Draw player character (angular, geometric)"""
        # Body - rectangle
        body_rect = pygame.Rect(self.player_x, self.player_y, 30, 40)
        color = GREEN if pygame.time.get_ticks() % 1000 < 500 else DARK_GREEN
        pygame.draw.rect(self.screen, color, body_rect)
        pygame.draw.rect(self.screen, RED, body_rect, 2)
        
        # Head - triangle
        head_points = [
            (self.player_x + 15, self.player_y - 10),
            (self.player_x + 5, self.player_y),
            (self.player_x + 25, self.player_y)
        ]
        pygame.draw.polygon(self.screen, color, head_points)
        pygame.draw.polygon(self.screen, RED, head_points, 2)
        
        # Eyes - glitching
        if random.random() < 0.9:
            pygame.draw.circle(self.screen, RED, (int(self.player_x + 10), int(self.player_y + 10)), 2)
            pygame.draw.circle(self.screen, RED, (int(self.player_x + 20), int(self.player_y + 10)), 2)
    
    def draw_environment(self):
        """Draw game environment"""
        # Background shapes
        for shape in self.bg_shapes:
            color = DARK_GREEN if random.random() > 0.3 else DARK_RED
            
            if shape["shape"] == "rect":
                rect = pygame.Rect(shape["x"], shape["y"], shape["size"], shape["size"])
                pygame.draw.rect(self.screen, color, rect, 2)
            elif shape["shape"] == "triangle":
                points = [
                    (shape["x"], shape["y"]),
                    (shape["x"] + shape["size"], shape["y"]),
                    (shape["x"] + shape["size"] // 2, shape["y"] - shape["size"])
                ]
                pygame.draw.polygon(self.screen, color, points, 2)
            else:  # lines
                pygame.draw.line(self.screen, color, 
                               (shape["x"], shape["y"]), 
                               (shape["x"] + shape["size"], shape["y"] + shape["size"]), 2)
        
        # Containers
        for container in self.containers:
            pygame.draw.rect(self.screen, GREEN, 
                           (container["x"], container["y"], container["width"], container["height"]), 3)
            # Inner lines
            for i in range(4):
                y = container["y"] + i * 50
                pygame.draw.line(self.screen, DARK_GREEN,
                               (container["x"], y),
                               (container["x"] + container["width"], y), 1)
        
        # Trash
        for item in self.trash_items:
            color = RED if random.random() > 0.5 else GREEN
            if item["shape"] == "rect":
                pygame.draw.rect(self.screen, color,
                               (item["x"], item["y"], item["size"], item["size"]))
            elif item["shape"] == "triangle":
                points = [
                    (item["x"], item["y"]),
                    (item["x"] + item["size"], item["y"]),
                    (item["x"] + item["size"] // 2, item["y"] - item["size"])
                ]
                pygame.draw.polygon(self.screen, color, points)
            else:  # cross
                pygame.draw.line(self.screen, color,
                               (item["x"], item["y"]),
                               (item["x"] + item["size"], item["y"] + item["size"]), 2)
                pygame.draw.line(self.screen, color,
                               (item["x"] + item["size"], item["y"]),
                               (item["x"], item["y"] + item["size"]), 2)
        
        # Platforms
        for platform in self.platforms:
            pygame.draw.rect(self.screen, GREEN,
                           (platform["x"], platform["y"], platform["width"], platform["height"]))
            pygame.draw.rect(self.screen, RED,
                           (platform["x"], platform["y"], platform["width"], platform["height"]), 2)
    
    def update_gameplay(self, keys):
        """Update gameplay physics"""
        # Horizontal movement
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player_x -= 5
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player_x += 5
        
        # Gravity
        self.player_vel_y += 0.5
        self.player_y += self.player_vel_y
        
        # Platform collision
        self.player_on_ground = False
        for platform in self.platforms:
            if (self.player_x + 30 > platform["x"] and 
                self.player_x < platform["x"] + platform["width"] and
                self.player_y + 40 > platform["y"] and
                self.player_y + 40 < platform["y"] + platform["height"] and
                self.player_vel_y > 0):
                self.player_y = platform["y"] - 40
                self.player_vel_y = 0
                self.player_on_ground = True
        
        # Jump
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.player_on_ground:
            self.player_vel_y = -12
        
        # Keep player in bounds
        self.player_x = max(0, min(self.player_x, SCREEN_WIDTH - 30))
    
    def run(self):
        """Main game loop"""
        dt = 0
        
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    
                    # Handle dialog responses
                    if self.state == "warnings":
                        if event.key == pygame.K_y:
                            if self.warning_stage < len(self.warning_dialogs):
                                self.warning_dialogs[self.warning_stage]["answered"] = True
                                self.warning_stage += 1
                                
                                if self.warning_stage >= len(self.warning_dialogs):
                                    self.state = "gameplay"
                        elif event.key == pygame.K_n:
                            # Force yes progression
                            if self.warning_stage < len(self.warning_dialogs):
                                self.warning_dialogs[self.warning_stage]["answered"] = True
                                self.warning_stage += 1
                                
                                if self.warning_stage >= len(self.warning_dialogs):
                                    self.state = "gameplay"
            
            # Clear screen
            self.screen.fill(BLACK)
            
            # Screen shake
            if random.random() < 0.05:
                self.screen_shake_x = random.randint(-3, 3)
                self.screen_shake_y = random.randint(-3, 3)
            else:
                self.screen_shake_x *= 0.5
                self.screen_shake_y *= 0.5
            
            if self.state == "boot":
                # Update and draw consoles
                all_complete = True
                for console in self.consoles:
                    self.update_console(console, dt)
                    self.draw_console(console)
                    if not console.completed:
                        all_complete = False
                
                if all_complete and not self.boot_complete:
                    self.boot_complete = True
                    self.state = "warnings"
            
            elif self.state == "warnings":
                # Keep showing consoles in background
                for console in self.consoles:
                    self.draw_console(console)
                
                # Show warning dialogs
                for i in range(self.warning_stage + 1):
                    if i < len(self.warning_dialogs):
                        self.draw_warning_dialog(self.warning_dialogs[i], i)
            
            elif self.state == "gameplay":
                keys = pygame.key.get_pressed()
                self.update_gameplay(keys)
                
                # Draw environment
                self.draw_environment()
                
                # Draw player
                self.draw_player()
                
                # Status text
                status_text = f"INTEGRITY: 43%  |  MEMORY: LOW  |  STATUS: CRITICAL"
                status_surf = self.font_small.render(status_text, True, RED)
                self.screen.blit(status_surf, (10, 10))
            
            # Apply glitch effects
            glitch_intensity = 1.0 if self.state == "boot" else 0.5
            self.glitch.apply_glitch(self.screen, glitch_intensity)
            self.glitch.add_noise(self.screen, 0.15)
            
            # Screen shake
            display_surface = pygame.display.get_surface()
            display_surface.scroll(int(self.screen_shake_x), int(self.screen_shake_y))
            
            pygame.display.flip()
            dt = self.clock.tick(60) / 1000.0
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
