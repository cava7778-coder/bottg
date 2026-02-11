# Fixing pygame.Clock AttributeError

## Problem Description

You're encountering this error:
```
AttributeError: module 'pygame' has no attribute 'Clock'
```

This typically happens when:
1. **Conflicting pygame installations** (pygame and pygame-ce installed together)
2. **Corrupted pygame installation**
3. **Import issues or incomplete installation**

## Quick Diagnosis

Run the diagnostic test script:
```bash
python pygame_clock_test.py
```

## Solutions

### Solution 1: Clean Reinstall (Most Common Fix)

**Windows (with virtual environment):**
```cmd
# Deactivate and delete old venv if exists
deactivate
rmdir /s /q venv

# Create fresh virtual environment
python -m venv venv
venv\Scripts\activate

# Clean install pygame
pip uninstall pygame pygame-ce -y
pip cache purge
pip install pygame
```

**Linux/Mac:**
```bash
# Deactivate and delete old venv if exists
deactivate
rm -rf venv

# Create fresh virtual environment
python3 -m venv venv
source venv/bin/activate

# Clean install pygame
pip uninstall pygame pygame-ce -y
pip cache purge
pip install pygame
```

### Solution 2: Resolve pygame/pygame-ce Conflict

If both pygame and pygame-ce are installed:

**Option A: Use pygame (recommended for compatibility)**
```bash
pip uninstall pygame pygame-ce -y
pip install pygame
```

**Option B: Use pygame-ce (Community Edition)**
```bash
pip uninstall pygame pygame-ce -y
pip install pygame-ce
```

Then update your imports:
```python
# Instead of: import pygame
import pygame_ce as pygame
```

### Solution 3: Force Reinstall

```bash
pip install --force-reinstall --no-cache-dir pygame
```

### Solution 4: Use pygame.time.Clock() Instead

Sometimes `pygame.Clock()` doesn't work but `pygame.time.Clock()` does:

```python
import pygame

pygame.init()

# Try this instead of pygame.Clock()
clock = pygame.time.Clock()

# Rest of your code
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    # Your game logic
    
    clock.tick(60)  # 60 FPS

pygame.quit()
```

## Verifying the Fix

After applying a solution, test it:

```python
import pygame
pygame.init()
clock = pygame.Clock()  # Should work now
print("✓ pygame.Clock is working!")
pygame.quit()
```

Or run the diagnostic script:
```bash
python pygame_clock_test.py
```

## Best Practices

1. **Always use virtual environments:**
   ```bash
   python -m venv venv
   # Activate before installing packages
   ```

2. **Don't mix pygame and pygame-ce:**
   - Choose one and stick with it
   - pygame-ce is a community fork with more features
   - pygame is the original, more stable

3. **Check your imports:**
   ```python
   import pygame  # Correct
   from pygame import *  # Avoid this
   ```

4. **Initialize before using Clock:**
   ```python
   pygame.init()  # Always call first
   clock = pygame.Clock()
   ```

## For Your EVA Game

Based on your error in `engine.py` line 70:

```python
# Current code (line 70 in engine.py):
self.clock = pygame.Clock()

# If the above doesn't work, try:
self.clock = pygame.time.Clock()
```

## Common Mistakes

❌ **Don't do this:**
```python
from pygame import Clock  # May not work
clock = Clock()
```

✅ **Do this instead:**
```python
import pygame
pygame.init()
clock = pygame.Clock()  # or pygame.time.Clock()
```

## Additional Resources

- [pygame Documentation](https://www.pygame.org/docs/)
- [pygame.time.Clock Documentation](https://www.pygame.org/docs/ref/time.html#pygame.time.Clock)
- [pygame Installation Guide](https://www.pygame.org/wiki/GettingStarted)

## Still Having Issues?

1. Check Python version: `python --version` (requires 3.8+)
2. Check pygame installation: `pip show pygame`
3. Try in a completely fresh virtual environment
4. Check for conflicting packages: `pip list | grep pygame`

## Quick Reference

| Issue | Solution |
|-------|----------|
| AttributeError: 'Clock' | Reinstall pygame or use `pygame.time.Clock()` |
| Both pygame & pygame-ce installed | Uninstall both, install one |
| Corrupted installation | Use `--force-reinstall` flag |
| Old pygame version | Update: `pip install --upgrade pygame` |
| Wrong Python version | Use Python 3.8 or higher |
