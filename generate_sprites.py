"""
Enhanced Sprite Generator for Rocket Rage
Generates high-quality sprites with proper transparent backgrounds
"""
import os
import pygame
import math
import random

pygame.init()

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
CYAN = (0, 255, 255)
BRIGHT_CYAN = (100, 255, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
BRIGHT_ORANGE = (255, 140, 0)
BLUE = (0, 100, 255)
BRIGHT_BLUE = (50, 150, 255)
LIGHT_BLUE = (173, 216, 230)
PURPLE = (128, 0, 128)
GREEN = (0, 255, 0)
LIME_GREEN = (50, 205, 50)
BRIGHT_GREEN = (100, 255, 100)
SILVER = (192, 192, 192)
LIGHT_SILVER = (220, 220, 220)
GREY = (128, 128, 128)
DARK_GREY = (80, 80, 80)
DARK_BLUE = (0, 50, 150)

def create_ship():
    """Create main player ship with transparent background"""
    surface = pygame.Surface((60, 80), pygame.SRCALPHA)
    
    # Main body - sleek rocket shape
    body_points = [
        (30, 0),      # Nose
        (20, 25),     # Top left
        (15, 50),     # Mid left
        (20, 70),     # Bottom left
        (40, 70),     # Bottom right
        (45, 50),     # Mid right
        (40, 25),     # Top right
    ]
    pygame.draw.polygon(surface, BRIGHT_BLUE, body_points)
    pygame.draw.polygon(surface, BLACK, body_points, 2)
    
    # Highlight on body
    highlight_points = [
        (30, 5),
        (22, 27),
        (17, 50),
        (22, 68),
        (38, 68),
        (43, 50),
        (38, 27),
    ]
    pygame.draw.polygon(surface, LIGHT_BLUE, highlight_points)
    
    # Cockpit/window
    pygame.draw.ellipse(surface, CYAN, (25, 15, 10, 12))
    pygame.draw.ellipse(surface, BRIGHT_CYAN, (27, 17, 6, 8))
    pygame.draw.ellipse(surface, BLACK, (25, 15, 10, 12), 1)
    
    # Wings/fins
    wing_left = [(20, 35), (10, 45), (12, 55), (20, 50)]
    wing_right = [(40, 35), (50, 45), (48, 55), (40, 50)]
    pygame.draw.polygon(surface, BLUE, wing_left)
    pygame.draw.polygon(surface, BLUE, wing_right)
    pygame.draw.polygon(surface, BLACK, wing_left, 2)
    pygame.draw.polygon(surface, BLACK, wing_right, 2)
    
    # Engine glow
    pygame.draw.ellipse(surface, ORANGE, (22, 65, 16, 12))
    pygame.draw.ellipse(surface, YELLOW, (24, 67, 12, 8))
    pygame.draw.ellipse(surface, WHITE, (26, 69, 8, 4))
    
    # Accent lines
    pygame.draw.line(surface, CYAN, (18, 30), (18, 45), 1)
    pygame.draw.line(surface, CYAN, (42, 30), (42, 45), 1)
    
    return surface

def create_asteroid():
    """Create asteroid with transparent background"""
    size = 40
    surface = pygame.Surface((size * 2 + 10, size * 2 + 10), pygame.SRCALPHA)
    center = (size + 5, size + 5)
    
    # Create irregular shape
    random.seed(42)
    points = []
    num_points = 12
    for i in range(num_points):
        angle = (i * 360 / num_points) * math.pi / 180
        radius = size + random.randint(-size//3, size//3)
        px = center[0] + radius * math.cos(angle)
        py = center[1] + radius * math.sin(angle)
        points.append((px, py))
    
    # Shadow layer
    shadow_points = [(p[0] + 3, p[1] + 3) for p in points]
    pygame.draw.polygon(surface, (40, 40, 40, 180), shadow_points)
    
    # Main body
    pygame.draw.polygon(surface, GREY, points)
    pygame.draw.polygon(surface, DARK_GREY, points, 2)
    
    # Texture with craters
    random.seed(42)
    for _ in range(5):
        spot_x = center[0] + random.randint(-size//2, size//2)
        spot_y = center[1] + random.randint(-size//2, size//2)
        if (spot_x - center[0])**2 + (spot_y - center[1])**2 < (size * 0.6)**2:
            pygame.draw.circle(surface, (60, 60, 60), (int(spot_x), int(spot_y)), 5)
            pygame.draw.circle(surface, (100, 100, 100), (int(spot_x), int(spot_y)), 3)
    
    # Highlight
    highlight_x = int(center[0] - size * 0.3)
    highlight_y = int(center[1] - size * 0.3)
    pygame.draw.circle(surface, (200, 200, 200), (highlight_x, highlight_y), 4)
    
    return surface

def create_meteor():
    """Create meteor/fireball with transparent background"""
    size = 30
    surface = pygame.Surface((size * 2 + 40, size * 2 + 10), pygame.SRCALPHA)
    center_x = size + 20
    center_y = size + 5
    center = (center_x, center_y)
    
    # Extended trail with gradient
    trail_length = 35
    for i in range(3):
        alpha = 200 - i * 60
        trail_points = [
            (center_x - size + i*2, center_y),
            (center_x - size - trail_length + i*3, center_y - trail_length // 3 + i*2),
            (center_x - size - trail_length + i*3, center_y + trail_length // 3 - i*2),
        ]
        if i == 0:
            color = (*RED, alpha)
        elif i == 1:
            color = (*ORANGE, alpha)
        else:
            color = (*YELLOW, alpha)
        pygame.draw.polygon(surface, color, trail_points)
    
    # Main body with layers
    pygame.draw.circle(surface, RED, center, size)
    pygame.draw.circle(surface, ORANGE, center, size - 2)
    pygame.draw.circle(surface, YELLOW, center, size - 4)
    pygame.draw.circle(surface, (255, 255, 200), center, size - 6)
    pygame.draw.circle(surface, WHITE, center, size - 8)
    
    # Sparks
    random.seed(123)
    for i in range(8):
        spark_x = center_x - size - random.randint(10, trail_length)
        spark_y = center_y + random.randint(-trail_length // 2, trail_length // 2)
        spark_size = random.randint(1, 3)
        spark_color = random.choice([YELLOW, ORANGE, RED])
        pygame.draw.circle(surface, spark_color, (spark_x, spark_y), spark_size)
        pygame.draw.circle(surface, WHITE, (spark_x, spark_y), spark_size // 2)
    
    return surface

def create_exhaust():
    """Create exhaust trail"""
    surface = pygame.Surface((30, 50), pygame.SRCALPHA)
    
    # Multiple layers for glow
    for layer in range(4):
        alpha = 200 - layer * 40
        size_offset = layer * 2
        exhaust_points = [
            (15, 0),
            (5 + size_offset, 40),
            (15, 50),
            (25 - size_offset, 40)
        ]
        color = (*LIGHT_BLUE, alpha)
        pygame.draw.polygon(surface, color, exhaust_points)
    
    # Main body
    inner_points = [(15, 5), (8, 35), (15, 45), (22, 35)]
    pygame.draw.polygon(surface, LIGHT_BLUE, inner_points)
    
    # Bright core
    core_points = [(15, 10), (11, 30), (15, 40), (19, 30)]
    pygame.draw.polygon(surface, CYAN, core_points)
    
    # Brightest center
    pygame.draw.circle(surface, WHITE, (15, 25), 4)
    pygame.draw.circle(surface, BRIGHT_CYAN, (15, 25), 2)
    
    return surface

def create_star(color_type='white'):
    """Create star sparkle"""
    size = 4
    surface = pygame.Surface((size * 4 + 4, size * 4 + 4), pygame.SRCALPHA)
    center = (size * 2 + 2, size * 2 + 2)
    
    if color_type == 'white':
        color = WHITE
        glow_color = (200, 200, 255)
    elif color_type == 'blue':
        color = (150, 150, 255)
        glow_color = (100, 100, 255)
    else:  # purple
        color = (255, 150, 255)
        glow_color = (200, 100, 255)
    
    # Outer glow
    for i in range(3):
        glow_size = size * 2 + i
        alpha = 100 - i * 30
        glow = (*glow_color[:2], min(255, glow_color[2] + alpha))
        pygame.draw.circle(surface, glow, center, glow_size, 1)
    
    # Four-pointed star
    points = [
        (center[0], center[1] - size * 2),
        (center[0] + size * 0.5, center[1] - size * 0.5),
        (center[0] + size * 2, center[1]),
        (center[0] + size * 0.5, center[1] + size * 0.5),
        (center[0], center[1] + size * 2),
        (center[0] - size * 0.5, center[1] + size * 0.5),
        (center[0] - size * 2, center[1]),
        (center[0] - size * 0.5, center[1] - size * 0.5),
    ]
    pygame.draw.polygon(surface, color, points)
    pygame.draw.circle(surface, WHITE, center, size)
    
    return surface

def main():
    """Generate all sprite images"""
    sprites_dir = "sprites"
    if not os.path.exists(sprites_dir):
        os.makedirs(sprites_dir)
    
    print("Generating enhanced sprite images...")
    
    # Generate main ship (only one now)
    print("  Creating ship sprite...")
    pygame.image.save(create_ship(), os.path.join(sprites_dir, "ship_0.png"))
    
    # Generate exhaust
    print("  Creating exhaust sprite...")
    pygame.image.save(create_exhaust(), os.path.join(sprites_dir, "exhaust.png"))
    
    # Generate obstacles
    print("  Creating obstacle sprites...")
    pygame.image.save(create_asteroid(), os.path.join(sprites_dir, "asteroid.png"))
    pygame.image.save(create_meteor(), os.path.join(sprites_dir, "meteor.png"))
    
    # Generate stars
    print("  Creating star sprites...")
    pygame.image.save(create_star('white'), os.path.join(sprites_dir, "star_white.png"))
    pygame.image.save(create_star('blue'), os.path.join(sprites_dir, "star_blue.png"))
    pygame.image.save(create_star('purple'), os.path.join(sprites_dir, "star_purple.png"))
    
    print(f"\nAll sprites generated successfully in '{sprites_dir}/' folder!")
    print("Note: The game will work without sound files, but you can add:")
    print("  - sounds/music.mp3 or sounds/music.ogg")
    print("  - sounds/shoot.wav")
    print("  - sounds/explosion.wav")
    print("  - sounds/level_complete.wav")

if __name__ == "__main__":
    main()
