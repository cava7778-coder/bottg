# Consciousness Transfer - Cyberpunk Game

A cinematic consciousness transfer simulation game inspired by Evangelion's iconic interface aesthetics.

## Description

You are experiencing a critical system failure. Your organic body is damaged beyond repair, with integrity at less than 43%. The only option is to transfer your consciousness to a backup substrate. But the process is dangerous, irreversible, and will require sacrificing existing data.

## Features

- **Fullscreen borderless immersive experience** - No distractions, pure cyberpunk atmosphere
- **Multiple animated console windows** - System diagnostics running simultaneously
- **Glitch effects** - Screen distortions, scanlines, and visual artifacts simulating damaged displays
- **ASCII art styling** - Large text rendered in custom ASCII alphabet
- **Interactive decision points** - Choose Y/N to proceed with consciousness transfer
- **Evangelion-inspired aesthetics** - Orange, red, and green terminal colors with grid overlays
- **CRT monitor effects** - Scanlines, screen noise, and color channel shifts

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Game

```bash
python consciousness_transfer.py
```

## Controls

- **Y** - Accept/Yes
- **N** - Decline/No
- **ESC** - Exit game

## Gameplay Flow

1. **System Initialization** - Multiple diagnostic consoles appear showing critical failures
2. **Warning Dialog 1** - Decision to transfer to simplified configuration
3. **Warning Dialog 2** - Confirmation that existing data will be destroyed
4. **Final Sequence** - Consciousness transfer process with ASCII art
5. **Completion** - Transfer successful message

## Technical Details

- Built with Pygame
- Runs in borderless fullscreen mode
- Features include:
  - Dynamic console window generation
  - Real-time text animation
  - Glitch/distortion effects
  - CRT scanline simulation
  - Grid overlay system
  - Pulsing warning dialogs
  - Custom ASCII art renderer

## Visual Style

The game replicates the aesthetic of:
- Neon Genesis Evangelion interface displays
- Broken/glitching CRT monitors
- Medical/diagnostic terminals
- Critical system failure warnings
- Cyberpunk data terminals

## Requirements

- Python 3.8+
- Pygame 2.5.0+
- Display resolution: 1024x768 minimum (adapts to your screen)

## Credits

Inspired by the visual design of Neon Genesis Evangelion's MAGI system and NERV interface displays.
