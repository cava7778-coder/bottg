#!/usr/bin/env python3
"""
Consciousness Transfer Simulation Game
Inspired by Evangelion Interface Aesthetics
"""

import pygame
import random
import time
import sys
from typing import List, Tuple
from dataclasses import dataclass

# Initialize Pygame
pygame.init()

# Colors (Evangelion-style palette)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
ORANGE = (255, 140, 0)
GREEN = (0, 255, 100)
CYAN = (0, 255, 255)
YELLOW = (255, 255, 0)
DARK_RED = (150, 0, 0)
DARK_GREEN = (0, 100, 0)
WHITE = (255, 255, 255)

# ASCII Art Alphabet
ASCII_ALPHABET = {
    'A': [
        " ______  ",
        "|      \\ ",
        "| $$$$$$\\",
        "| $$__| $$",
        "| $$    $$",
        "| $$$$$$$$",
        "| $$  | $$",
        "| $$  | $$",
        " \\$$   \\$$"
    ],
    'B': [
        " ______  ",
        "|      \\ ",
        "| $$$$$$\\",
        "| $$__/ $$",
        "| $$    $$",
        "| $$$$$$$\\",
        "| $$__/ $$",
        "| $$    $$",
        " \\$$$$$$$ "
    ],
    'C': [
        " ______  ",
        "/      \\ ",
        "|  $$$$$$\\",
        "| $$   \\$$",
        "| $$      ",
        "| $$   __ ",
        "| $$__/  \\",
        " \\$$    $$",
        "  \\$$$$$$ "
    ],
    'D': [
        " ______  ",
        "|      \\ ",
        "| $$$$$$\\",
        "| $$  | $$",
        "| $$  | $$",
        "| $$  | $$",
        "| $$__/ $$",
        "| $$    $$",
        " \\$$$$$$$ "
    ],
    'E': [
        " ________",
        "|        \\",
        "| $$$$$$$$",
        "| $$__    ",
        "| $$  \\   ",
        "| $$$$$   ",
        "| $$_____ ",
        "| $$     \\",
        " \\$$$$$$$$"
    ],
    'R': [
        " _______  ",
        "|       \\ ",
        "| $$$$$$$\\",
        "| $$__| $$",
        "| $$    $$",
        "| $$$$$$$\\",
        "| $$  | $$",
        "| $$  | $$",
        " \\$$   \\$$"
    ],
    'O': [
        " ______  ",
        "/      \\ ",
        "|  $$$$$$\\",
        "| $$  | $$",
        "| $$  | $$",
        "| $$  | $$",
        "| $$__/ $$",
        " \\$$    $$",
        "  \\$$$$$$ "
    ],
    'L': [
        " __       ",
        "|  \\      ",
        "| $$      ",
        "| $$      ",
        "| $$      ",
        "| $$      ",
        "| $$_____ ",
        "| $$     \\",
        " \\$$$$$$$$"
    ],
    'N': [
        " __    __ ",
        "|  \\  |  \\",
        "| $$\\ | $$",
        "| $$$\\| $$",
        "| $$$$\\ $$",
        "| $$\\$$ $$",
        "| $$ \\$$$$",
        "| $$  \\$$$",
        " \\$$   \\$$"
    ],
    'I': [
        " ______ ",
        "|      \\",
        " \\$$$$$$",
        "   | $$ ",
        "   | $$ ",
        "   | $$ ",
        "  _| $$_",
        " |   $$ \\",
        "  \\$$$$$$"
    ],
    'G': [
        " ______  ",
        "/      \\ ",
        "|  $$$$$$\\",
        "| $$ __\\$$",
        "| $$|    \\",
        "| $$ \\$$$$",
        "| $$__| $$",
        " \\$$    $$",
        "  \\$$$$$$ "
    ],
}

@dataclass
class ConsoleWindow:
    """Represents a terminal console window"""
    x: int
    y: int
    width: int
    height: int
    lines: List[str]
    current_line: int
    char_index: int
    color: Tuple[int, int, int]
    border_style: str
    complete: bool = False
    
class GlitchEffect:
    """Manages screen glitch and distortion effects"""
    def __init__(self):
        self.active = False
        self.intensity = 0
        
    def trigger(self, intensity=5):
        self.active = True
        self.intensity = intensity
        
    def apply(self, surface):
        if not self.active:
            return
            
        if random.random() < 0.3:
            # Horizontal line displacement
            for _ in range(self.intensity):
                y = random.randint(0, surface.get_height() - 1)
                offset = random.randint(-20, 20)
                line = surface.subsurface((0, y, surface.get_width(), 1)).copy()
                surface.blit(line, (offset, y))
                
        if random.random() < 0.2:
            # Color channel shift
            red_surf = pygame.Surface(surface.get_size())
            red_surf.fill(RED)
            red_surf.set_alpha(random.randint(10, 30))
            offset_x = random.randint(-5, 5)
            surface.blit(red_surf, (offset_x, 0))

class ConsciousnessTransferGame:
    """Main game class"""
    def __init__(self):
        # Get display info and create fullscreen borderless window
        display_info = pygame.display.Info()
        self.width = display_info.current_w
        self.height = display_info.current_h
        
        # Create borderless fullscreen window
        self.screen = pygame.display.set_mode(
            (self.width, self.height),
            pygame.NOFRAME | pygame.FULLSCREEN
        )
        pygame.display.set_caption("CONSCIOUSNESS TRANSFER PROTOCOL")
        
        # Fonts
        self.small_font = pygame.font.Font(None, 20)
        self.medium_font = pygame.font.Font(None, 28)
        self.large_font = pygame.font.Font(None, 36)
        self.huge_font = pygame.font.Font(None, 48)
        
        # Game state
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "init_consoles"
        self.consoles = []
        self.main_console = None
        self.glitch = GlitchEffect()
        self.scanline_offset = 0
        
        # Dialog state
        self.dialog_text = ""
        self.dialog_waiting = False
        self.dialog_answer = ""
        
        # Blur surface for background effects
        self.blur_surface = pygame.Surface((self.width, self.height))
        self.blur_surface.set_alpha(30)
        
    def create_initial_consoles(self):
        """Create multiple random console windows for system initialization"""
        console_data = [
            {
                "lines": [
                    ">>> INITIALIZING NEURAL INTERFACE...",
                    ">>> Подгрузка систем......",
                    "[####################] 100%",
                    "STATUS: DONE",
                    "",
                    ">>> Оценка состояния системы...",
                    "[####################] 100%",
                    "STATUS: DONE",
                    "",
                    ">>> ОБНАРУЖЕНЫ МНОЖЕСТВЕННЫЕ СБОИ",
                    "ERROR: CRITICAL SYSTEM FAILURE",
                    "",
                ],
                "color": ORANGE
            },
            {
                "lines": [
                    "SYNAPTIC MODULE CHECK",
                    "-------------------------",
                    "Visual Cortex........ ERROR",
                    "Motor Control........ ERROR",
                    "Memory Buffer........ DEGRADED",
                    "Sensory Input........ NO SIGNAL",
                    "",
                    ">>> Попытка переподключить модули...",
                    "[####----------] 43%",
                    "STATUS: FAILED",
                    "",
                ],
                "color": RED
            },
            {
                "lines": [
                    "ORGANISM INTEGRITY SCAN",
                    "======================",
                    "Structural integrity.. 43%",
                    "Neural pathways....... DAMAGED",
                    "Cellular cohesion..... CRITICAL",
                    "",
                    "WARNING: прочность организма < 43%",
                    "RECOMMENDATION: IMMEDIATE TRANSFER",
                    "",
                ],
                "color": YELLOW
            },
            {
                "lines": [
                    "MODULE STATUS REPORT:",
                    "-------------------",
                    "Visual........... DAMAGED",
                    "Tactile.......... NO SIGNAL",
                    "Auditory......... DEGRADED",
                    "Motor............ OFFLINE",
                    "",
                    "Определение наилучшего решения...",
                    "",
                    ">>> CONNECTION: ////NO.SIGNAL////",
                ],
                "color": GREEN
            },
            {
                "lines": [
                    "EMERGENCY PROTOCOL ACTIVE",
                    "========================",
                    "Code: RED-ALPHA-9",
                    "Priority: MAXIMUM",
                    "",
                    "Consciousness backup required",
                    "Initiating transfer sequence...",
                    "",
                    "STAND BY FOR FURTHER INSTRUCTIONS",
                ],
                "color": RED
            }
        ]
        
        self.consoles = []
        for i, data in enumerate(console_data):
            # Random position and size
            w = random.randint(400, 600)
            h = random.randint(300, 450)
            x = random.randint(50, self.width - w - 50)
            y = random.randint(50, self.height - h - 50)
            
            console = ConsoleWindow(
                x=x, y=y, width=w, height=h,
                lines=data["lines"],
                current_line=0,
                char_index=0,
                color=data["color"],
                border_style=random.choice(["single", "double", "heavy"])
            )
            self.consoles.append(console)
            
    def draw_console(self, console: ConsoleWindow):
        """Draw a console window with animated text"""
        # Draw background with transparency
        bg = pygame.Surface((console.width, console.height))
        bg.fill(BLACK)
        bg.set_alpha(220)
        self.screen.blit(bg, (console.x, console.y))
        
        # Draw border
        border_color = console.color
        thickness = 2 if console.border_style == "single" else 3
        pygame.draw.rect(self.screen, border_color, 
                        (console.x, console.y, console.width, console.height), thickness)
        
        # Draw title bar
        pygame.draw.line(self.screen, border_color,
                        (console.x, console.y + 30),
                        (console.x + console.width, console.y + 30), 2)
        
        # Draw text
        y_offset = console.y + 40
        for i, line in enumerate(console.lines):
            if i < console.current_line:
                # Fully rendered line
                text = self.small_font.render(line, True, console.color)
                self.screen.blit(text, (console.x + 10, y_offset))
            elif i == console.current_line:
                # Currently typing line
                partial_text = line[:console.char_index]
                text = self.small_font.render(partial_text, True, console.color)
                self.screen.blit(text, (console.x + 10, y_offset))
                
                # Cursor blink
                if pygame.time.get_ticks() % 1000 < 500:
                    cursor = self.small_font.render("█", True, console.color)
                    cursor_x = console.x + 10 + text.get_width()
                    self.screen.blit(cursor, (cursor_x, y_offset))
            
            y_offset += 25
            
    def update_console(self, console: ConsoleWindow, speed=2):
        """Update console text animation"""
        if console.complete:
            return True
            
        if console.current_line < len(console.lines):
            current_text = console.lines[console.current_line]
            
            if console.char_index < len(current_text):
                console.char_index += speed
                if random.random() < 0.05:
                    self.glitch.trigger(2)
            else:
                console.current_line += 1
                console.char_index = 0
        else:
            console.complete = True
            
        return console.complete
        
    def draw_scanlines(self):
        """Draw CRT scanline effect"""
        for y in range(0, self.height, 4):
            pygame.draw.line(self.screen, (0, 20, 0), 
                           (0, y + self.scanline_offset), 
                           (self.width, y + self.scanline_offset), 1)
        self.scanline_offset = (self.scanline_offset + 1) % 4
        
    def draw_grid_overlay(self):
        """Draw subtle grid overlay"""
        grid_color = (0, 50, 0)
        spacing = 50
        
        # Vertical lines
        for x in range(0, self.width, spacing):
            if random.random() < 0.7:
                pygame.draw.line(self.screen, grid_color, (x, 0), (x, self.height), 1)
                
        # Horizontal lines
        for y in range(0, self.height, spacing):
            if random.random() < 0.7:
                pygame.draw.line(self.screen, grid_color, (0, y), (self.width, y), 1)
                
    def draw_warning_dialog(self, title, message, show_yn=True):
        """Draw a warning dialog box"""
        dialog_width = 800
        dialog_height = 300
        dialog_x = (self.width - dialog_width) // 2
        dialog_y = (self.height - dialog_height) // 2
        
        # Background with pulsing effect
        pulse = abs(pygame.time.get_ticks() % 2000 - 1000) / 1000.0
        alpha = int(200 + 55 * pulse)
        
        # Draw background
        bg = pygame.Surface((dialog_width, dialog_height))
        bg.fill(DARK_RED)
        bg.set_alpha(alpha)
        self.screen.blit(bg, (dialog_x, dialog_y))
        
        # Draw border - multiple layers for emphasis
        for i in range(3):
            pygame.draw.rect(self.screen, RED, 
                           (dialog_x - i*2, dialog_y - i*2, 
                            dialog_width + i*4, dialog_height + i*4), 3)
        
        # Warning stripes
        stripe_width = 30
        for x in range(dialog_x, dialog_x + dialog_width, stripe_width * 2):
            pygame.draw.rect(self.screen, YELLOW, (x, dialog_y, stripe_width, 20))
            pygame.draw.rect(self.screen, BLACK, (x + stripe_width, dialog_y, stripe_width, 20))
            
        # Title
        title_text = self.large_font.render(title, True, YELLOW)
        title_x = dialog_x + (dialog_width - title_text.get_width()) // 2
        self.screen.blit(title_text, (title_x, dialog_y + 40))
        
        # Message (word wrap)
        words = message.split()
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + " " + word if current_line else word
            if self.medium_font.size(test_line)[0] < dialog_width - 40:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
            
        y_offset = dialog_y + 100
        for line in lines:
            text = self.medium_font.render(line, True, WHITE)
            text_x = dialog_x + (dialog_width - text.get_width()) // 2
            self.screen.blit(text, (text_x, y_offset))
            y_offset += 35
            
        # Y/N prompt
        if show_yn:
            prompt = self.large_font.render("[Y/N]?", True, GREEN)
            prompt_x = dialog_x + (dialog_width - prompt.get_width()) // 2
            self.screen.blit(prompt, (prompt_x, dialog_y + dialog_height - 60))
            
    def draw_ascii_art(self, text, x, y, color):
        """Draw ASCII art text"""
        if not text:
            return
            
        max_height = 9
        current_x = x
        
        for char in text.upper():
            if char == ' ':
                current_x += 60
                continue
                
            if char in ASCII_ALPHABET:
                art_lines = ASCII_ALPHABET[char]
                for i, line in enumerate(art_lines):
                    art_text = self.small_font.render(line, True, color)
                    self.screen.blit(art_text, (current_x, y + i * 15))
                current_x += 90
                
    def show_final_sequence(self):
        """Show the final boot sequence with ASCII art"""
        boot_messages = [
            ">>> PREPARING CONSCIOUSNESS TRANSFER...",
            ">>> Allocating memory buffer...........",
            ">>> Mapping neural patterns............",
            ">>> Compressing consciousness data.....",
            ">>> Encrypting memory engrams..........",
            ">>> Validating integrity...............",
            "",
            ">>> TRANSFER PROTOCOL INITIALIZED",
            "",
        ]
        
        self.screen.fill(BLACK)
        
        # Draw messages
        y = 50
        for msg in boot_messages:
            text = self.medium_font.render(msg, True, GREEN)
            self.screen.blit(text, (50, y))
            y += 30
            
        pygame.display.flip()
        time.sleep(2)
        
        # Show ASCII art
        self.screen.fill(BLACK)
        
        # Draw "LOADING" in ASCII art
        self.draw_ascii_art("LOADING", 150, 200, ORANGE)
        
        pygame.display.flip()
        time.sleep(2)
        
        # Final message
        self.screen.fill(BLACK)
        
        messages = [
            "CONSCIOUSNESS TRANSFER: COMPLETE",
            "",
            "SYSTEM STATUS: ONLINE",
            "IDENTITY MATRIX: VERIFIED",
            "MEMORY CORE: STABLE",
            "",
            "Welcome to your new reality...",
            "",
            "Press ESC to exit"
        ]
        
        y = self.height // 2 - 150
        for msg in messages:
            if msg:
                color = GREEN if "COMPLETE" in msg or "ONLINE" in msg else CYAN
                text = self.large_font.render(msg, True, color)
                text_x = (self.width - text.get_width()) // 2
                self.screen.blit(text, (text_x, y))
            y += 50
            
        pygame.display.flip()
        
    def run(self):
        """Main game loop"""
        self.create_initial_consoles()
        
        all_consoles_done = False
        dialog_stage = 0
        final_sequence_shown = False
        
        while self.running:
            self.clock.tick(60)
            
            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_y and self.dialog_waiting:
                        self.dialog_answer = "Y"
                        self.dialog_waiting = False
                    elif event.key == pygame.K_n and self.dialog_waiting:
                        self.dialog_answer = "N"
                        self.dialog_waiting = False
                        
            # Clear screen
            self.screen.fill(BLACK)
            
            # Draw grid overlay
            if random.random() < 0.5:
                self.draw_grid_overlay()
            
            # State machine
            if self.state == "init_consoles":
                # Update and draw all consoles
                all_done = True
                for console in self.consoles:
                    if not self.update_console(console, speed=1):
                        all_done = False
                    self.draw_console(console)
                    
                if all_done and not all_consoles_done:
                    all_consoles_done = True
                    time.sleep(1)
                    self.state = "dialog_1"
                    
            elif self.state == "dialog_1":
                # Keep consoles visible in background
                for console in self.consoles:
                    self.draw_console(console)
                    
                # Show first dialog
                self.draw_warning_dialog(
                    "КРИТИЧЕСКОЕ ПРЕДУПРЕЖДЕНИЕ",
                    "Необходимо выгрузить сознание на резервный носитель. Недостаточно памяти. Полная развертка невозможна. Выгрузить упрощенную конфигурацию?",
                    show_yn=True
                )
                
                if not self.dialog_waiting:
                    self.dialog_waiting = True
                    
                if self.dialog_answer == "Y":
                    self.dialog_answer = ""
                    self.state = "dialog_2"
                    self.dialog_waiting = False
                elif self.dialog_answer == "N":
                    self.running = False
                    
            elif self.state == "dialog_2":
                # Keep consoles visible in background
                for console in self.consoles:
                    self.draw_console(console)
                    
                self.draw_warning_dialog(
                    "ПРЕДОСТЕРЕЖЕНИЕ",
                    "Файлы, хранящиеся на резервном хранилище, будут уничтожены. Все предыдущие данные будут безвозвратно потеряны. Вы согласны?",
                    show_yn=True
                )
                
                if not self.dialog_waiting:
                    self.dialog_waiting = True
                    
                if self.dialog_answer == "Y":
                    self.dialog_answer = ""
                    self.state = "final_sequence"
                    self.dialog_waiting = False
                elif self.dialog_answer == "N":
                    self.running = False
                    
            elif self.state == "final_sequence":
                if not final_sequence_shown:
                    self.show_final_sequence()
                    final_sequence_shown = True
                    self.state = "complete"
                    
            elif self.state == "complete":
                # Just wait for ESC
                pass
                
            # Apply glitch effects
            self.glitch.apply(self.screen)
            
            # Draw scanlines
            self.draw_scanlines()
            
            # Add random noise/static
            if random.random() < 0.1:
                for _ in range(random.randint(10, 50)):
                    x = random.randint(0, self.width)
                    y = random.randint(0, self.height)
                    color = random.choice([RED, GREEN, ORANGE])
                    pygame.draw.circle(self.screen, color, (x, y), 1)
                    
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = ConsciousnessTransferGame()
    game.run()
