#!/usr/bin/env python3
"""
Test script to diagnose and demonstrate pygame.Clock issue fix
"""

import sys

def test_pygame_clock():
    """Test if pygame.Clock is accessible"""
    print("=" * 60)
    print("PYGAME.CLOCK DIAGNOSTIC TEST")
    print("=" * 60)
    print()
    
    # Step 1: Check pygame installation
    print("[1/5] Checking pygame installation...")
    try:
        import pygame
        print(f"✓ pygame version: {pygame.version.ver}")
        print(f"✓ pygame file location: {pygame.__file__}")
    except ImportError as e:
        print(f"✗ Error importing pygame: {e}")
        print("\nSOLUTION: Install pygame with: pip install pygame")
        return False
    
    print()
    
    # Step 2: Check for pygame-ce conflict
    print("[2/5] Checking for pygame-ce conflict...")
    try:
        import pygame_ce
        print("⚠ WARNING: pygame-ce is installed alongside pygame!")
        print("This can cause conflicts. See solutions below.")
        has_conflict = True
    except ImportError:
        print("✓ No pygame-ce conflict detected")
        has_conflict = False
    
    print()
    
    # Step 3: List available pygame attributes
    print("[3/5] Checking pygame.Clock availability...")
    if hasattr(pygame, 'Clock'):
        print("✓ pygame.Clock is available")
        has_clock = True
    else:
        print("✗ pygame.Clock is NOT available")
        print(f"Available pygame attributes: {[attr for attr in dir(pygame) if not attr.startswith('_')][:10]}...")
        has_clock = False
    
    print()
    
    # Step 4: Try to initialize pygame and create Clock
    print("[4/5] Testing pygame initialization and Clock creation...")
    try:
        pygame.init()
        print("✓ pygame.init() successful")
        
        if has_clock:
            clock = pygame.Clock()
            print("✓ pygame.Clock() created successfully")
            print(f"✓ Clock object type: {type(clock)}")
            
            # Test Clock functionality
            clock.tick(60)
            print("✓ clock.tick(60) works correctly")
            
            pygame.quit()
            print("✓ pygame.quit() successful")
            print()
            print("=" * 60)
            print("SUCCESS! pygame.Clock is working correctly.")
            print("=" * 60)
            return True
        else:
            print("✗ Cannot create Clock - attribute not found")
    except AttributeError as e:
        print(f"✗ AttributeError: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
    
    print()
    
    # Step 5: Provide solutions
    print("[5/5] SOLUTIONS TO FIX THE ISSUE:")
    print("-" * 60)
    
    if has_conflict:
        print("\n⚠ CONFLICT DETECTED: pygame and pygame-ce installed together")
        print("\nOption A: Remove pygame-ce, keep pygame:")
        print("  pip uninstall pygame-ce")
        print("  pip uninstall pygame")
        print("  pip install pygame")
        
        print("\nOption B: Remove pygame, use pygame-ce instead:")
        print("  pip uninstall pygame")
        print("  pip uninstall pygame-ce")
        print("  pip install pygame-ce")
        print("  # Then import pygame_ce as pygame in your code")
    else:
        print("\n🔧 Try these solutions in order:")
        print("\n1. Reinstall pygame (clean install):")
        print("   pip uninstall pygame")
        print("   pip cache purge")
        print("   pip install pygame")
        
        print("\n2. Check for corrupted installation:")
        print("   pip install --force-reinstall pygame")
        
        print("\n3. Use pygame-ce (Community Edition) instead:")
        print("   pip uninstall pygame")
        print("   pip install pygame-ce")
        print("   # Import as: import pygame_ce as pygame")
        
        print("\n4. Check Python version compatibility:")
        print(f"   Current Python: {sys.version}")
        print("   Ensure you're using Python 3.8+")
        
        print("\n5. Virtual environment (recommended):")
        print("   python -m venv venv")
        print("   # Windows: venv\\Scripts\\activate")
        print("   # Linux/Mac: source venv/bin/activate")
        print("   pip install pygame")
    
    print()
    print("=" * 60)
    print("For more help, visit: https://www.pygame.org/wiki/GettingStarted")
    print("=" * 60)
    
    return False


def demonstrate_clock_usage():
    """Demonstrate correct pygame.Clock usage"""
    print("\n" + "=" * 60)
    print("PYGAME.CLOCK USAGE DEMONSTRATION")
    print("=" * 60)
    print()
    
    code_example = '''
# Correct way to use pygame.Clock:

import pygame

# Initialize pygame
pygame.init()

# Create clock instance
clock = pygame.time.Clock()  # Alternative: pygame.Clock()

# Main game loop
running = True
while running:
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    # Your game logic here
    # ...
    
    # Update display
    # pygame.display.flip()
    
    # Control frame rate (60 FPS)
    clock.tick(60)
    
    # Optional: Get actual FPS
    fps = clock.get_fps()
    print(f"FPS: {fps:.2f}")

pygame.quit()
'''
    
    print("Example code:")
    print(code_example)
    
    print("\nKey points:")
    print("- Always call pygame.init() before creating Clock")
    print("- Use clock.tick(fps) at the end of your game loop")
    print("- clock.tick() returns milliseconds since last call")
    print("- Use clock.get_fps() to monitor actual frame rate")
    print()


if __name__ == "__main__":
    print("\n")
    success = test_pygame_clock()
    
    if success:
        demonstrate_clock_usage()
    
    print("\nTest completed.")
    sys.exit(0 if success else 1)
