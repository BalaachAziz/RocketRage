import pygame
import random
import math
import sys
import os
import json

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants - iPhone-like aspect ratio (9:16) upscaled for PC
# Use a reasonable scale that fits most screens (max height ~1000px)
BASE_WIDTH = 450
BASE_HEIGHT = 800
SCALE = 1.2  # Scale that fits most screens (540x960)
SCREEN_WIDTH = int(BASE_WIDTH * SCALE)
SCREEN_HEIGHT = int(BASE_HEIGHT * SCALE)
FPS = 60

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
DARK_PURPLE = (25, 25, 50)
DEEP_PURPLE = (15, 15, 35)
GREEN = (0, 255, 0)
LIME_GREEN = (50, 205, 50)
BRIGHT_GREEN = (100, 255, 100)
SILVER = (192, 192, 192)
GREY = (128, 128, 128)
DARK_GREY = (80, 80, 80)

# Settings file
SETTINGS_FILE = "settings.json"

class Settings:
    def __init__(self):
        self.music_enabled = True
        self.sound_enabled = True
        self.load()
    
    def load(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, 'r') as f:
                    data = json.load(f)
                    self.music_enabled = data.get('music_enabled', True)
                    self.sound_enabled = data.get('sound_enabled', True)
            except:
                pass
    
    def save(self):
        with open(SETTINGS_FILE, 'w') as f:
            json.dump({
                'music_enabled': self.music_enabled,
                'sound_enabled': self.sound_enabled
            }, f)

class SpriteSheet:
    """Helper class for loading sprite images"""
    SPRITES_DIR = "sprites"
    
    @staticmethod
    def load_image(filename):
        """Load an image file"""
        filepath = os.path.join(SpriteSheet.SPRITES_DIR, filename)
        if os.path.exists(filepath):
            try:
                image = pygame.image.load(filepath).convert_alpha()
                return image
            except Exception:
                return None
        return None

class Star(pygame.sprite.Sprite):
    def __init__(self, x, y, size, speed):
        super().__init__()
        self.size = size
        self.speed = speed
        self.twinkle = random.uniform(0, 2 * math.pi)
        self.twinkle_speed = random.uniform(0.05, 0.15)
        self.color_type = random.choice(['white', 'blue', 'purple'])
        
        # Create sprite
        img = SpriteSheet.load_image(f"star_{self.color_type}.png")
        if img:
            self.image = pygame.transform.scale(img, (size * 4, size * 4))
        else:
            self.image = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
            color = WHITE if self.color_type == 'white' else (150, 150, 255) if self.color_type == 'blue' else (255, 150, 255)
            pygame.draw.circle(self.image, color, (size * 2, size * 2), size)
        
        self.rect = self.image.get_rect(center=(x, y))
        self.original_image = self.image.copy()
        self.alpha = random.randint(150, 255)
        
    def update(self):
        self.rect.y += self.speed
        self.twinkle += self.twinkle_speed
        
        twinkle_alpha = int(self.alpha * (0.7 + 0.3 * math.sin(self.twinkle)))
        self.image = self.original_image.copy()
        self.image.set_alpha(twinkle_alpha)
        
        if self.rect.y > SCREEN_HEIGHT:
            self.rect.y = 0
            self.rect.x = random.randint(0, SCREEN_WIDTH)

class Ship(pygame.sprite.Sprite):
    def __init__(self, x, y, speed_level=0, blaster_power=0, upgrade_level=0):
        super().__init__()
        # Speed upgrade: base 8, +2 per level up to level 5 (max 18)
        self.base_speed = 8
        self.speed = self.base_speed + (speed_level * 2)
        self.speed = min(self.speed, 18)  # Cap at level 5
        
        self.health = 100
        self.tilt = 0
        self.max_tilt = 25
        self.tilt_speed = 5
        self.upgrade_level = upgrade_level  # 0-4 for visual changes
        self.blaster_power = blaster_power  # 0-4 for bullet types
        
        # Create ship sprite based on upgrade level
        self._create_ship_sprite()
        
        self.original_image = self.image.copy()
        self.rect = self.image.get_rect(center=(x, y))
        self.base_y = y
    
    def _create_ship_sprite(self):
        """Create ship sprite based on upgrade level - dramatically changes shape"""
        # Ship gets bigger with upgrades
        base_width = 60
        base_height = 80
        size_mult = 1.0 + (self.upgrade_level * 0.15)  # Gets 15% bigger per level
        size = (int(base_width * size_mult), int(base_height * size_mult))
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        center_x = size[0] // 2
        
        # Color progression: blue -> purple -> red
        if self.upgrade_level == 0:
            main_color = BLUE
            accent_color = CYAN
        elif self.upgrade_level == 1:
            main_color = (100, 50, 200)  # Purple-blue
            accent_color = (150, 100, 255)
        elif self.upgrade_level == 2:
            main_color = (150, 0, 150)  # Purple
            accent_color = (200, 50, 200)
        elif self.upgrade_level == 3:
            main_color = (200, 0, 100)  # Red-purple
            accent_color = (255, 50, 150)
        else:  # level 4+
            main_color = RED
            accent_color = ORANGE
        
        # Ship body shape changes dramatically with upgrades
        if self.upgrade_level == 0:
            # Basic triangular ship
            body_points = [(center_x, 0), (center_x - 15, 40), (center_x - 10, size[1] - 10), 
                          (center_x + 10, size[1] - 10), (center_x + 15, 40)]
        elif self.upgrade_level == 1:
            # More streamlined
            body_points = [(center_x, 0), (center_x - 12, 30), (center_x - 18, 50), 
                          (center_x - 12, size[1] - 8), (center_x + 12, size[1] - 8),
                          (center_x + 18, 50), (center_x + 12, 30)]
        elif self.upgrade_level == 2:
            # Fighter jet style
            body_points = [(center_x, 0), (center_x - 10, 20), (center_x - 20, 40),
                          (center_x - 18, 60), (center_x - 12, size[1] - 6),
                          (center_x + 12, size[1] - 6), (center_x + 18, 60),
                          (center_x + 20, 40), (center_x + 10, 20)]
        elif self.upgrade_level == 3:
            # Advanced fighter with more angles
            body_points = [(center_x, 0), (center_x - 8, 15), (center_x - 15, 30),
                          (center_x - 22, 45), (center_x - 20, 65), (center_x - 15, size[1] - 4),
                          (center_x + 15, size[1] - 4), (center_x + 20, 65),
                          (center_x + 22, 45), (center_x + 15, 30), (center_x + 8, 15)]
        else:  # level 4 - Ultimate ship
            # Most advanced shape with aggressive angles
            body_points = [(center_x, 0), (center_x - 6, 12), (center_x - 12, 25),
                          (center_x - 20, 38), (center_x - 25, 55), (center_x - 22, 75),
                          (center_x - 18, size[1] - 2), (center_x + 18, size[1] - 2),
                          (center_x + 22, 75), (center_x + 25, 55), (center_x + 20, 38),
                          (center_x + 12, 25), (center_x + 6, 12)]
        
        pygame.draw.polygon(self.image, main_color, body_points)
        pygame.draw.polygon(self.image, BLACK, body_points, 2)
        
        # Highlight
        lighter = tuple(min(255, c + 40) for c in main_color)
        highlight_points = [(p[0] * 0.95 + center_x * 0.05, p[1] * 0.9 + 2) for p in body_points]
        pygame.draw.polygon(self.image, lighter, highlight_points)
        
        # Cockpit - gets more advanced
        if self.upgrade_level <= 1:
            pygame.draw.ellipse(self.image, accent_color, (center_x - 5, 12, 10, 12))
            pygame.draw.ellipse(self.image, BLACK, (center_x - 5, 12, 10, 12), 1)
        elif self.upgrade_level == 2:
            pygame.draw.ellipse(self.image, accent_color, (center_x - 6, 10, 12, 14))
            pygame.draw.ellipse(self.image, BLACK, (center_x - 6, 10, 12, 14), 1)
            pygame.draw.ellipse(self.image, CYAN, (center_x - 4, 12, 8, 10))
        else:
            # Advanced cockpit with multiple windows
            pygame.draw.ellipse(self.image, accent_color, (center_x - 7, 8, 14, 16))
            pygame.draw.ellipse(self.image, BLACK, (center_x - 7, 8, 14, 16), 1)
            pygame.draw.ellipse(self.image, CYAN, (center_x - 5, 10, 10, 12))
            pygame.draw.ellipse(self.image, WHITE, (center_x - 3, 12, 6, 8))
        
        # Wings - dramatically change shape and size
        wing_extension = self.upgrade_level * 8
        wing_thickness = 1 + self.upgrade_level * 0.5
        
        if self.upgrade_level == 0:
            # Small basic wings
            wing_left = [(center_x - 15, 35), (center_x - 25, 45), (center_x - 20, 50)]
            wing_right = [(center_x + 15, 35), (center_x + 25, 45), (center_x + 20, 50)]
        elif self.upgrade_level == 1:
            # Medium swept wings
            wing_left = [(center_x - 12, 30), (center_x - 28, 42), (center_x - 30, 55), (center_x - 20, 52)]
            wing_right = [(center_x + 12, 30), (center_x + 28, 42), (center_x + 30, 55), (center_x + 20, 52)]
        elif self.upgrade_level == 2:
            # Large delta wings
            wing_left = [(center_x - 10, 28), (center_x - 32, 38), (center_x - 35, 60), (center_x - 18, 58)]
            wing_right = [(center_x + 10, 28), (center_x + 32, 38), (center_x + 35, 60), (center_x + 18, 58)]
        elif self.upgrade_level == 3:
            # Dual wings (front and back)
            # Front wings
            wing_left = [(center_x - 8, 25), (center_x - 35, 35), (center_x - 38, 50), (center_x - 15, 48)]
            wing_right = [(center_x + 8, 25), (center_x + 35, 35), (center_x + 38, 50), (center_x + 15, 48)]
            pygame.draw.polygon(self.image, main_color, wing_left)
            pygame.draw.polygon(self.image, main_color, wing_right)
            pygame.draw.polygon(self.image, BLACK, wing_left, 2)
            pygame.draw.polygon(self.image, BLACK, wing_right, 2)
            # Back wings
            wing_left = [(center_x - 12, 55), (center_x - 30, 65), (center_x - 28, 70)]
            wing_right = [(center_x + 12, 55), (center_x + 30, 65), (center_x + 28, 70)]
        else:  # level 4
            # Triple wing system
            # Top wings
            wing_left = [(center_x - 6, 22), (center_x - 38, 32), (center_x - 40, 48), (center_x - 12, 46)]
            wing_right = [(center_x + 6, 22), (center_x + 38, 32), (center_x + 40, 48), (center_x + 12, 46)]
            pygame.draw.polygon(self.image, main_color, wing_left)
            pygame.draw.polygon(self.image, main_color, wing_right)
            pygame.draw.polygon(self.image, BLACK, wing_left, 2)
            pygame.draw.polygon(self.image, BLACK, wing_right, 2)
            # Middle wings
            wing_left = [(center_x - 10, 50), (center_x - 35, 60), (center_x - 32, 68)]
            wing_right = [(center_x + 10, 50), (center_x + 35, 60), (center_x + 32, 68)]
            pygame.draw.polygon(self.image, main_color, wing_left)
            pygame.draw.polygon(self.image, main_color, wing_right)
            pygame.draw.polygon(self.image, BLACK, wing_left, 2)
            pygame.draw.polygon(self.image, BLACK, wing_right, 2)
            # Bottom wings
            wing_left = [(center_x - 14, 70), (center_x - 28, 75), (center_x - 25, 78)]
            wing_right = [(center_x + 14, 70), (center_x + 28, 75), (center_x + 25, 78)]
        
        if self.upgrade_level < 3:
            pygame.draw.polygon(self.image, main_color, wing_left)
            pygame.draw.polygon(self.image, main_color, wing_right)
            pygame.draw.polygon(self.image, BLACK, wing_left, 2)
            pygame.draw.polygon(self.image, BLACK, wing_right, 2)
        elif self.upgrade_level == 3:
            pygame.draw.polygon(self.image, main_color, wing_left)
            pygame.draw.polygon(self.image, main_color, wing_right)
            pygame.draw.polygon(self.image, BLACK, wing_left, 2)
            pygame.draw.polygon(self.image, BLACK, wing_right, 2)
        else:
            pygame.draw.polygon(self.image, main_color, wing_left)
            pygame.draw.polygon(self.image, main_color, wing_right)
            pygame.draw.polygon(self.image, BLACK, wing_left, 2)
            pygame.draw.polygon(self.image, BLACK, wing_right, 2)
        
        # Engines - more and bigger with upgrades
        num_engines = 1 + self.upgrade_level // 2  # 1, 1, 2, 2, 3 engines
        engine_y = size[1] - 15
        engine_spacing = 12
        
        for i in range(num_engines):
            engine_x = center_x - (num_engines - 1) * engine_spacing // 2 + i * engine_spacing
            engine_width = 8 + self.upgrade_level * 2
            engine_height = 10 + self.upgrade_level * 2
            
            # Engine glow - gets brighter with upgrades
            glow_intensity = min(255, 150 + self.upgrade_level * 25)
            pygame.draw.ellipse(self.image, ORANGE, (engine_x - engine_width//2, engine_y, engine_width, engine_height))
            pygame.draw.ellipse(self.image, YELLOW, (engine_x - engine_width//2 + 1, engine_y + 1, engine_width - 2, engine_height - 2))
            if self.upgrade_level >= 2:
                pygame.draw.ellipse(self.image, WHITE, (engine_x - engine_width//2 + 2, engine_y + 2, engine_width - 4, engine_height - 4))
        
        # Accent lines and details - more with upgrades
        for i in range(min(5, self.upgrade_level + 2)):
            y_pos = 20 + i * 8
            pygame.draw.line(self.image, accent_color, (center_x - 18, y_pos), (center_x - 18, y_pos + 3), 1)
            pygame.draw.line(self.image, accent_color, (center_x + 18, y_pos), (center_x + 18, y_pos + 3), 1)
        
        # Additional details for high levels
        if self.upgrade_level >= 3:
            # Side thrusters
            pygame.draw.circle(self.image, accent_color, (center_x - 22, 60), 3)
            pygame.draw.circle(self.image, accent_color, (center_x + 22, 60), 3)
        
        if self.upgrade_level >= 4:
            # Wing tips with glow
            pygame.draw.circle(self.image, CYAN, (center_x - 38, 40), 2)
            pygame.draw.circle(self.image, CYAN, (center_x + 38, 40), 2)
        
    def update(self, move_direction):
        """Update ship position based on arrow key input"""
        if move_direction != 0:
            self.rect.centerx += move_direction * self.speed
            
            # Apply tilt
            if move_direction > 0:
                self.tilt = min(self.max_tilt, self.tilt + self.tilt_speed)
            else:
                self.tilt = max(-self.max_tilt, self.tilt - self.tilt_speed)
        else:
            # Return to center when not moving
            if self.tilt > 0:
                self.tilt = max(0, self.tilt - self.tilt_speed * 2)
            elif self.tilt < 0:
                self.tilt = min(0, self.tilt + self.tilt_speed * 2)
        
        # Apply tilt
        current_center = self.rect.center
        if abs(self.tilt) > 0.5:
            self.image = pygame.transform.rotate(self.original_image, -self.tilt)
            self.rect = self.image.get_rect(center=current_center)
        else:
            self.image = self.original_image.copy()
            self.rect = self.image.get_rect(center=(self.rect.centerx, self.base_y))
        
        # Keep ship on screen
        self.rect.centerx = max(self.rect.width // 2, min(SCREEN_WIDTH - self.rect.width // 2, self.rect.centerx))
        self.rect.centery = self.base_y
    
    def shoot(self, blaster_power):
        """Create bullet(s) based on blaster power level"""
        bullets = []
        center_x = self.rect.centerx
        
        if blaster_power == 0:
            # Small skinny blast
            bullets.append(Bullet(center_x, self.rect.top, 0))
        elif blaster_power == 1:
            # Medium blast
            bullets.append(Bullet(center_x, self.rect.top, 1))
        elif blaster_power == 2:
            # Wide blast (3 bullets)
            bullets.append(Bullet(center_x - 15, self.rect.top, 1))
            bullets.append(Bullet(center_x, self.rect.top, 1))
            bullets.append(Bullet(center_x + 15, self.rect.top, 1))
        elif blaster_power == 3:
            # Big blast (5 bullets)
            for offset in [-20, -10, 0, 10, 20]:
                bullets.append(Bullet(center_x + offset, self.rect.top, 2))
        else:  # level 4
            # Bomb type with AOE (large explosive)
            bullets.append(Bullet(center_x, self.rect.top, 3))
        
        return bullets

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, bullet_type=0):
        super().__init__()
        self.bullet_type = bullet_type
        self.speed = 15 + bullet_type * 2
        
        if bullet_type == 0:
            # Small skinny
            self.image = pygame.Surface((4, 20), pygame.SRCALPHA)
            pygame.draw.rect(self.image, CYAN, (0, 0, 4, 20))
            pygame.draw.rect(self.image, WHITE, (1, 0, 2, 15))
            self.damage = 1
            self.aoe_radius = 0
        elif bullet_type == 1:
            # Medium
            self.image = pygame.Surface((8, 25), pygame.SRCALPHA)
            pygame.draw.rect(self.image, BRIGHT_BLUE, (0, 0, 8, 25))
            pygame.draw.rect(self.image, CYAN, (2, 0, 4, 20))
            pygame.draw.rect(self.image, WHITE, (3, 0, 2, 15))
            self.damage = 1
            self.aoe_radius = 0
        elif bullet_type == 2:
            # Wide
            self.image = pygame.Surface((12, 30), pygame.SRCALPHA)
            pygame.draw.rect(self.image, BRIGHT_BLUE, (0, 0, 12, 30))
            pygame.draw.rect(self.image, CYAN, (3, 0, 6, 25))
            pygame.draw.rect(self.image, WHITE, (4, 0, 4, 20))
            self.damage = 1
            self.aoe_radius = 0
        else:  # type 3 - Bomb with AOE
            self.image = pygame.Surface((20, 35), pygame.SRCALPHA)
            # Outer glow
            pygame.draw.circle(self.image, ORANGE, (10, 10), 10)
            pygame.draw.circle(self.image, YELLOW, (10, 10), 8)
            pygame.draw.circle(self.image, WHITE, (10, 10), 5)
            # Trail
            pygame.draw.polygon(self.image, RED, [(10, 10), (5, 35), (15, 35)])
            self.damage = 2
            self.aoe_radius = 40
        
        self.rect = self.image.get_rect(center=(x, y))
    
    def update(self):
        self.rect.y -= self.speed
        if self.rect.bottom < 0:
            self.kill()
    
    def get_aoe_damage(self):
        """Return AOE radius for bomb type bullets"""
        return self.aoe_radius

class Obstacle(pygame.sprite.Sprite):
    def __init__(self, x, y, obstacle_type, level=1, is_big_fireball=False):
        super().__init__()
        self.obstacle_type = obstacle_type
        self.level = level
        self.is_big_fireball = is_big_fireball
        
        # Health system: asteroids = 1, meteors/fireballs = 3
        if obstacle_type == "asteroid":
            self.health = 1
            self.max_health = 1
            self.size = random.randint(25, 45)
            self.speed = random.uniform(2 + level * 0.3, 4 + level * 0.5)
            self.rotation = 0
            self.rotation_speed = random.uniform(-5, 5)
            
            img = SpriteSheet.load_image("asteroid.png")
            if img:
                self.image = pygame.transform.scale(img, (self.size * 2, self.size * 2))
            else:
                self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
                pygame.draw.circle(self.image, GREY, (self.size, self.size), self.size)
                
        elif obstacle_type == "meteor" or obstacle_type == "fireball":
            self.health = 3
            self.max_health = 3
            if is_big_fireball:
                self.size = 60  # Big fireball
                self.speed = random.uniform(8 + level * 0.5, 12 + level * 0.8)
            else:
                self.size = random.randint(20, 35)
                self.speed = random.uniform(4 + level * 0.4, 6 + level * 0.6)
            
            img = SpriteSheet.load_image("meteor.png")
            if img:
                scale = 1.5 if is_big_fireball else 1.0
                self.image = pygame.transform.scale(img, (int((self.size * 2 + 20) * scale), int(self.size * 2 * scale)))
            else:
                size_mult = 1.5 if is_big_fireball else 1.0
                self.image = pygame.Surface((int((self.size * 2 + 20) * size_mult), int(self.size * 2 * size_mult)), pygame.SRCALPHA)
                pygame.draw.circle(self.image, RED, (int((self.size + 10) * size_mult), int(self.size * size_mult)), int(self.size * size_mult))
        
        self.rect = self.image.get_rect(center=(x, y))
        self.original_image = self.image.copy()
    
    def take_damage(self):
        """Take damage and return True if destroyed"""
        self.health -= 1
        return self.health <= 0
        
    def update(self):
        self.rect.y += self.speed
        if self.obstacle_type == "asteroid":
            self.rotation += self.rotation_speed
            self.image = pygame.transform.rotate(self.original_image, self.rotation)
            self.rect = self.image.get_rect(center=self.rect.center)
        
    def is_off_screen(self):
        return self.rect.y > SCREEN_HEIGHT + self.rect.height

class Planet(pygame.sprite.Sprite):
    def __init__(self, level):
        super().__init__()
        # Planet gets closer as level increases (starts far, gets closer)
        # Level 1: starts at top of screen, Level 10: very close
        # Make it visible by starting closer and making it larger
        base_y = -300 + (level - 1) * 50  # Start closer, get closer faster
        # Planet size increases with level (gets bigger as it gets closer)
        self.radius = 80 + (level - 1) * 15  # Level 1: 80, Level 10: 215
        size = self.radius * 2 + 100
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        center = (size // 2, size // 2)
        
        # Draw planet with atmosphere
        # Outer glow
        for i in range(3):
            glow_radius = self.radius + 10 + i * 5
            alpha = 50 - i * 15
            glow_color = (*PURPLE, alpha)
            pygame.draw.circle(self.image, glow_color, center, glow_radius)
        
        # Main planet
        pygame.draw.circle(self.image, PURPLE, center, self.radius)
        
        # Surface details
        for _ in range(12):
            spot_x = center[0] + random.randint(-self.radius//2, self.radius//2)
            spot_y = center[1] + random.randint(-self.radius//2, self.radius//2)
            if (spot_x - center[0])**2 + (spot_y - center[1])**2 < (self.radius * 0.8)**2:
                darker = tuple(max(0, c - 30) for c in PURPLE)
                pygame.draw.circle(self.image, darker, (spot_x, spot_y), self.radius // 6)
        
        # Highlight
        highlight_x = int(center[0] - self.radius * 0.3)
        highlight_y = int(center[1] - self.radius * 0.3)
        highlight_color = tuple(min(255, c + 40) for c in PURPLE)
        pygame.draw.circle(self.image, highlight_color, (highlight_x, highlight_y), self.radius // 4)
        
        # Rings for higher levels
        if level >= 5:
            ring_color = (150, 100, 200, 100)
            pygame.draw.ellipse(self.image, ring_color, (center[0] - self.radius * 1.3, center[1] - 5, 
                                                         self.radius * 2.6, 10), 2)
        
        self.rect = self.image.get_rect(center=(SCREEN_WIDTH // 2, base_y))
        self.base_y = base_y
    
    def update(self):
        # Planet slowly moves down (gets closer)
        self.rect.y += 0.2  # Slightly faster movement
        if self.rect.y > SCREEN_HEIGHT + self.radius:
            self.rect.y = self.base_y

class LevelData:
    """Defines level difficulty parameters"""
    LEVELS = [
        # Level 1: 5 asteroids then 1 BIG fast fireball
        {"asteroids": 5, "meteors": 0, "big_fireball": 1, "spawn_delay": 100, "speed_mult": 1.0},
        # Level 2: Progressive difficulty
        {"asteroids": 8, "meteors": 3, "big_fireball": 0, "spawn_delay": 80, "speed_mult": 1.3},
        # Level 3: More meteors
        {"asteroids": 10, "meteors": 5, "big_fireball": 1, "spawn_delay": 70, "speed_mult": 1.6},
        # Level 4: Increasing difficulty
        {"asteroids": 12, "meteors": 8, "big_fireball": 0, "spawn_delay": 60, "speed_mult": 1.9},
        # Level 5: Balanced
        {"asteroids": 10, "meteors": 12, "big_fireball": 2, "spawn_delay": 50, "speed_mult": 2.2},
        # Level 6: Getting harder
        {"asteroids": 15, "meteors": 15, "big_fireball": 1, "spawn_delay": 45, "speed_mult": 2.5},
        # Level 7: More meteors
        {"asteroids": 12, "meteors": 20, "big_fireball": 2, "spawn_delay": 40, "speed_mult": 2.8},
        # Level 8: Intense
        {"asteroids": 18, "meteors": 25, "big_fireball": 3, "spawn_delay": 35, "speed_mult": 3.1},
        # Level 9: Very hard
        {"asteroids": 15, "meteors": 30, "big_fireball": 4, "spawn_delay": 30, "speed_mult": 3.4},
        # Level 10: Extreme - Fireballs everywhere
        {"asteroids": 20, "meteors": 40, "big_fireball": 5, "spawn_delay": 25, "speed_mult": 3.8},
    ]

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Rocket Rage")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, int(72 * SCALE))
        self.font_medium = pygame.font.Font(None, int(48 * SCALE))
        self.font_small = pygame.font.Font(None, int(36 * SCALE))
        
        self.settings = Settings()
        self.state = "main_menu"
        self.current_level = 1
        self.level_scroll_offset = 0
        
        # Upgrade system
        self.upgrade_tokens = 0
        self.speed_upgrade = 0  # 0-5
        self.blaster_power = 0  # 0-4
        self.blaster_capacity = 10  # 10-100
        self.current_blasts = 10
        
        # Victory animation
        self.victory_animation_frame = 0
        self.victory_animation_complete = False
        
        # Sprite groups
        self.stars = pygame.sprite.Group()
        self.obstacles = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.all_sprites = pygame.sprite.Group()
        self.planet = None
        
        self.player = None
        self.score = 0
        self.obstacle_spawn_timer = 0
        self.obstacle_count = {"asteroids": 0, "meteors": 0, "big_fireball": 0}
        self.level_complete = False
        
        # Audio
        self.sound_shoot = None
        self.sound_explosion = None
        self.sound_level_complete = None
        self._load_audio()
        
        # Initialize background
        self._init_background()
    
    def _load_audio(self):
        """Load audio files or create silent placeholders"""
        try:
            # Try to load sound effects
            if os.path.exists("sounds/shoot.wav"):
                self.sound_shoot = pygame.mixer.Sound("sounds/shoot.wav")
            if os.path.exists("sounds/explosion.wav"):
                self.sound_explosion = pygame.mixer.Sound("sounds/explosion.wav")
            if os.path.exists("sounds/level_complete.wav"):
                self.sound_level_complete = pygame.mixer.Sound("sounds/level_complete.wav")
        except Exception:
            pass
    
    def _play_sound(self, sound):
        """Play a sound effect if enabled"""
        if sound and self.settings.sound_enabled:
            try:
                sound.play()
            except:
                pass
    
    def _init_background(self):
        for _ in range(100):
            star = Star(
                random.randint(0, SCREEN_WIDTH),
                random.randint(0, SCREEN_HEIGHT),
                random.randint(1, 3),
                random.uniform(0.5, 2)
            )
            self.stars.add(star)
            self.all_sprites.add(star)
    
    def start_level(self, level):
        """Start a specific level"""
        self.current_level = level
        self.state = "playing"
        # Position ship near bottom but visible on screen
        ship_y = SCREEN_HEIGHT - 120
        # Calculate upgrade level for visual (based on total upgrades)
        total_upgrades = self.speed_upgrade + self.blaster_power + (self.blaster_capacity - 10) // 20
        upgrade_level = min(4, total_upgrades // 3)  # 0-4 visual levels
        
        self.player = Ship(SCREEN_WIDTH // 2, ship_y, self.speed_upgrade, self.blaster_power, upgrade_level)
        self.current_blasts = self.blaster_capacity  # Reset blasts
        self.score = 0
        self.obstacles.empty()
        self.bullets.empty()
        self.obstacle_spawn_timer = 0
        self.obstacle_count = {"asteroids": 0, "meteors": 0, "big_fireball": 0}
        self.level_complete = False
        
        # Create planet for this level
        self.planet = Planet(level)
        
        level_data = LevelData.LEVELS[level - 1]
        self.max_obstacles = level_data["asteroids"] + level_data["meteors"] + level_data.get("big_fireball", 0)
        self.spawn_delay = level_data["spawn_delay"]
        self.level_data = level_data
        
        # Play music
        if self.settings.music_enabled:
            try:
                pygame.mixer.music.stop()
                # Try to load and play music
                if os.path.exists("sounds/music.mp3"):
                    pygame.mixer.music.load("sounds/music.mp3")
                    pygame.mixer.music.play(-1)  # Loop
                elif os.path.exists("sounds/music.ogg"):
                    pygame.mixer.music.load("sounds/music.ogg")
                    pygame.mixer.music.play(-1)  # Loop
            except Exception:
                pass
    
    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == "playing":
                            self.state = "main_menu"
                        elif self.state in ["level_select", "settings", "upgrade"]:
                            self.state = "main_menu"
                    elif self.state == "playing":
                        # Shooting with UP arrow
                        if (event.key == pygame.K_UP or event.key == pygame.K_w) and self.current_blasts > 0:
                            bullets = self.player.shoot(self.blaster_power)
                            for bullet in bullets:
                                self.bullets.add(bullet)
                                self.all_sprites.add(bullet)
                            self.current_blasts -= 1
                            self._play_sound(self.sound_shoot)
                    elif self.state == "upgrade":
                        # Upgrade menu controls
                        if event.key == pygame.K_1:
                            if self.upgrade_tokens > 0 and self.speed_upgrade < 5:
                                self.speed_upgrade += 1
                                self.upgrade_tokens -= 1
                        elif event.key == pygame.K_2:
                            if self.upgrade_tokens > 0 and self.blaster_power < 4:
                                self.blaster_power += 1
                                self.upgrade_tokens -= 1
                        elif event.key == pygame.K_3:
                            if self.upgrade_tokens > 0 and self.blaster_capacity < 100:
                                self.blaster_capacity = min(100, self.blaster_capacity + 10)
                                self.upgrade_tokens -= 1
                        elif event.key == pygame.K_RETURN:
                            # Continue to next level
                            if self.current_level < 10:
                                self.start_level(self.current_level + 1)
                            else:
                                self.state = "game_over"
                    elif self.state == "victory":
                        # Skip animation or continue after it completes
                        if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                            if self.victory_animation_complete:
                                # Continue playing level 10 infinitely
                                self.start_level(10)
                            else:
                                # Skip to end of animation
                                self.victory_animation_frame = 600  # Jump to end
                                self.victory_animation_complete = True
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        if self.state == "main_menu":
                            # Check menu buttons
                            y = event.pos[1]
                            if 300 * SCALE <= y <= 360 * SCALE:
                                self.start_level(1)
                            elif 380 * SCALE <= y <= 440 * SCALE:
                                self.state = "level_select"
                            elif 460 * SCALE <= y <= 520 * SCALE:
                                self.state = "settings"
                        elif self.state == "level_select":
                            # Level selection with scroll
                            for i in range(10):
                                y_pos = 200 * SCALE + i * 60 * SCALE - self.level_scroll_offset
                                if y_pos <= event.pos[1] <= y_pos + 50 * SCALE:
                                    self.start_level(i + 1)
                                    break
                        elif self.state == "settings":
                            # Settings buttons
                            y = event.pos[1]
                            if 300 * SCALE <= y <= 360 * SCALE:
                                self.settings.music_enabled = not self.settings.music_enabled
                                self.settings.save()
                                if not self.settings.music_enabled:
                                    pygame.mixer.music.stop()
                            elif 380 * SCALE <= y <= 440 * SCALE:
                                self.settings.sound_enabled = not self.settings.sound_enabled
                                self.settings.save()
                            elif 500 * SCALE <= y <= 560 * SCALE:
                                self.state = "main_menu"
                elif event.type == pygame.MOUSEWHEEL:
                    if self.state == "level_select":
                        self.level_scroll_offset = max(0, min(600 * SCALE, self.level_scroll_offset - event.y * 30))
            
            if self.state == "main_menu":
                self.draw_main_menu()
            elif self.state == "level_select":
                self.draw_level_select()
            elif self.state == "settings":
                self.draw_settings()
            elif self.state == "playing":
                self.update_game()
                self.draw_game()
            elif self.state == "upgrade":
                self.draw_upgrade_menu()
            elif self.state == "victory":
                self.update_victory_animation()
                self.draw_victory_animation()
            elif self.state == "game_over":
                self.draw_game_over()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()
    
    def draw_main_menu(self):
        # Background
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(DEEP_PURPLE[0] * (1 - ratio) + DARK_PURPLE[0] * ratio)
            g = int(DEEP_PURPLE[1] * (1 - ratio) + DARK_PURPLE[1] * ratio)
            b = int(DEEP_PURPLE[2] * (1 - ratio) + DARK_PURPLE[2] * ratio)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        self.stars.update()
        self.stars.draw(self.screen)
        
        # Title
        title = self.font_large.render("ROCKET RAGE", True, CYAN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150 * SCALE))
        self.screen.blit(title, title_rect)
        
        # Buttons
        button_y = 300 * SCALE
        for i, text in enumerate(["START", "LEVELS", "SETTINGS"]):
            color = WHITE if 300 * SCALE + i * 80 * SCALE <= pygame.mouse.get_pos()[1] <= 360 * SCALE + i * 80 * SCALE else GREY
            button = self.font_medium.render(text, True, color)
            button_rect = button.get_rect(center=(SCREEN_WIDTH // 2, button_y + i * 80 * SCALE))
            self.screen.blit(button, button_rect)
    
    def draw_level_select(self):
        # Background
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(DEEP_PURPLE[0] * (1 - ratio) + DARK_PURPLE[0] * ratio)
            g = int(DEEP_PURPLE[1] * (1 - ratio) + DARK_PURPLE[1] * ratio)
            b = int(DEEP_PURPLE[2] * (1 - ratio) + DARK_PURPLE[2] * ratio)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        self.stars.update()
        self.stars.draw(self.screen)
        
        # Title
        title = self.font_medium.render("SELECT LEVEL", True, CYAN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100 * SCALE))
        self.screen.blit(title, title_rect)
        
        # Level buttons with scroll
        for i in range(10):
            y_pos = 200 * SCALE + i * 60 * SCALE - self.level_scroll_offset
            if y_pos > -50 * SCALE and y_pos < SCREEN_HEIGHT + 50 * SCALE:  # Only draw visible buttons
                mouse_y = pygame.mouse.get_pos()[1]
                color = CYAN if y_pos <= mouse_y <= y_pos + 50 * SCALE else WHITE
                level_text = self.font_small.render(f"Level {i + 1}", True, color)
                level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, y_pos + 25 * SCALE))
                self.screen.blit(level_text, level_rect)
    
    def draw_settings(self):
        # Background
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(DEEP_PURPLE[0] * (1 - ratio) + DARK_PURPLE[0] * ratio)
            g = int(DEEP_PURPLE[1] * (1 - ratio) + DARK_PURPLE[1] * ratio)
            b = int(DEEP_PURPLE[2] * (1 - ratio) + DARK_PURPLE[2] * ratio)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        self.stars.update()
        self.stars.draw(self.screen)
        
        # Title
        title = self.font_medium.render("SETTINGS", True, CYAN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150 * SCALE))
        self.screen.blit(title, title_rect)
        
        # Music toggle
        music_text = f"Music: {'ON' if self.settings.music_enabled else 'OFF'}"
        music_color = GREEN if self.settings.music_enabled else RED
        music = self.font_small.render(music_text, True, music_color)
        music_rect = music.get_rect(center=(SCREEN_WIDTH // 2, 330 * SCALE))
        self.screen.blit(music, music_rect)
        
        # Sound toggle
        sound_text = f"Sound: {'ON' if self.settings.sound_enabled else 'OFF'}"
        sound_color = GREEN if self.settings.sound_enabled else RED
        sound = self.font_small.render(sound_text, True, sound_color)
        sound_rect = sound.get_rect(center=(SCREEN_WIDTH // 2, 410 * SCALE))
        self.screen.blit(sound, sound_rect)
        
        # Back button
        back = self.font_small.render("BACK", True, WHITE)
        back_rect = back.get_rect(center=(SCREEN_WIDTH // 2, 530 * SCALE))
        self.screen.blit(back, back_rect)
    
    def draw_upgrade_menu(self):
        """Draw upgrade menu after level completion"""
        # Background
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(DEEP_PURPLE[0] * (1 - ratio) + DARK_PURPLE[0] * ratio)
            g = int(DEEP_PURPLE[1] * (1 - ratio) + DARK_PURPLE[1] * ratio)
            b = int(DEEP_PURPLE[2] * (1 - ratio) + DARK_PURPLE[2] * ratio)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        self.stars.update()
        self.stars.draw(self.screen)
        
        # Title
        title = self.font_medium.render("LEVEL COMPLETE!", True, GREEN)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100 * SCALE))
        self.screen.blit(title, title_rect)
        
        tokens_text = self.font_small.render(f"Upgrade Tokens: {self.upgrade_tokens}", True, YELLOW)
        tokens_rect = tokens_text.get_rect(center=(SCREEN_WIDTH // 2, 150 * SCALE))
        self.screen.blit(tokens_text, tokens_rect)
        
        # Upgrade options
        y_start = 220 * SCALE
        options = [
            (f"1. Speed ({self.speed_upgrade}/5)", self.speed_upgrade < 5),
            (f"2. Blaster Power ({self.blaster_power}/4)", self.blaster_power < 4),
            (f"3. Blaster Capacity ({self.blaster_capacity}/100)", self.blaster_capacity < 100),
        ]
        
        for i, (text, available) in enumerate(options):
            color = CYAN if available and self.upgrade_tokens > 0 else GREY
            option_text = self.font_small.render(text, True, color)
            option_rect = option_text.get_rect(center=(SCREEN_WIDTH // 2, y_start + i * 60 * SCALE))
            self.screen.blit(option_text, option_rect)
        
        # Continue button
        continue_text = self.font_small.render("Press ENTER to Continue", True, WHITE)
        continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100 * SCALE))
        self.screen.blit(continue_text, continue_rect)
    
    def update_game(self):
        # Handle arrow key movement
        keys = pygame.key.get_pressed()
        move_direction = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_direction = -1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_direction = 1
        
        
        # Update player
        self.player.update(move_direction)
        
        # Update sprites
        self.stars.update()
        self.bullets.update()
        self.obstacles.update()
        if self.planet:
            self.planet.update()
        
        # Spawn obstacles
        if not self.level_complete:
            level_data = self.level_data
            self.obstacle_spawn_timer += 1
            
            if self.obstacle_spawn_timer >= self.spawn_delay:
                total_spawned = self.obstacle_count["asteroids"] + self.obstacle_count["meteors"] + self.obstacle_count["big_fireball"]
                if total_spawned < self.max_obstacles:
                    self.obstacle_spawn_timer = 0
                    
                    # Decide what to spawn (priority: asteroids -> meteors -> big fireball)
                    if self.obstacle_count["asteroids"] < level_data["asteroids"]:
                        obstacle = Obstacle(
                            random.randint(50, SCREEN_WIDTH - 50),
                            -50,
                            "asteroid",
                            self.current_level
                        )
                        self.obstacles.add(obstacle)
                        self.all_sprites.add(obstacle)
                        self.obstacle_count["asteroids"] += 1
                    elif self.obstacle_count["meteors"] < level_data["meteors"]:
                        obstacle = Obstacle(
                            random.randint(50, SCREEN_WIDTH - 50),
                            -50,
                            "meteor",
                            self.current_level
                        )
                        self.obstacles.add(obstacle)
                        self.all_sprites.add(obstacle)
                        self.obstacle_count["meteors"] += 1
                    elif self.obstacle_count["big_fireball"] < level_data.get("big_fireball", 0):
                        obstacle = Obstacle(
                            random.randint(50, SCREEN_WIDTH - 50),
                            -50,
                            "fireball",
                            self.current_level,
                            is_big_fireball=True
                        )
                        self.obstacles.add(obstacle)
                        self.all_sprites.add(obstacle)
                        self.obstacle_count["big_fireball"] += 1
                else:
                    # All obstacles spawned, wait for them to clear
                    if len(self.obstacles) == 0:
                        self.level_complete = True
                        self._play_sound(self.sound_level_complete)
        
        # Bullet collisions with health system and AOE
        bullets_to_remove = []
        for bullet in self.bullets.sprites():
            if bullet.bullet_type == 3:  # Bomb type with AOE
                # Check if bomb hits any obstacle
                hits = pygame.sprite.spritecollide(bullet, self.obstacles, False)
                if hits:
                    # Bomb explodes on contact - apply AOE damage
                    bullet_center = bullet.rect.center
                    aoe_radius = bullet.get_aoe_damage()
                    for obstacle in self.obstacles.sprites():
                        obstacle_center = obstacle.rect.center
                        distance = math.sqrt((bullet_center[0] - obstacle_center[0])**2 + 
                                           (bullet_center[1] - obstacle_center[1])**2)
                        if distance <= aoe_radius:
                            if obstacle.take_damage():
                                obstacle.kill()
                                self.score += 10
                                self._play_sound(self.sound_explosion)
                            else:
                                self._play_sound(self.sound_explosion)
                    bullets_to_remove.append(bullet)
            else:
                # Normal bullet collision
                hits = pygame.sprite.spritecollide(bullet, self.obstacles, False)
                if hits:
                    bullets_to_remove.append(bullet)
                    for obstacle in hits:
                        if obstacle.take_damage():
                            obstacle.kill()
                            self.score += 10
                            self._play_sound(self.sound_explosion)
                        else:
                            self._play_sound(self.sound_explosion)
        
        # Remove bullets that hit
        for bullet in bullets_to_remove:
            bullet.kill()
        
        # Player collisions
        hits = pygame.sprite.spritecollide(self.player, self.obstacles, True)
        for hit in hits:
            self.player.health -= 10
            self._play_sound(self.sound_explosion)
            if self.player.health <= 0:
                self.state = "game_over"
        
        # Remove off-screen obstacles
        for obstacle in self.obstacles.sprites():
            if obstacle.is_off_screen():
                obstacle.kill()
        
        # Check level complete
        if self.level_complete and len(self.obstacles) == 0:
            if self.current_level == 10:
                # Level 10 complete - show victory animation
                self.state = "victory"
                self.victory_animation_frame = 0
                self.victory_animation_complete = False
                self._play_sound(self.sound_level_complete)
            else:
                # Give upgrade token and show upgrade menu
                self.upgrade_tokens += 1
                self.state = "upgrade"
                self._play_sound(self.sound_level_complete)
    
    def draw_game(self):
        # Background - transitions from blue to red as levels progress
        level_progress = (self.current_level - 1) / 9.0  # 0.0 to 1.0
        # Start with blue (DEEP_PURPLE/DARK_PURPLE), end with red
        start_color = DEEP_PURPLE
        end_color = (50, 0, 0)  # Dark red
        mid_color = (25, 0, 25)  # Dark purple-red
        
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            # Interpolate between start and end colors based on level
            if level_progress < 0.5:
                # Blue to purple-red
                blend = level_progress * 2
                r = int(start_color[0] * (1 - blend) + mid_color[0] * blend)
                g = int(start_color[1] * (1 - blend) + mid_color[1] * blend)
                b = int(start_color[2] * (1 - blend) + mid_color[2] * blend)
            else:
                # Purple-red to red
                blend = (level_progress - 0.5) * 2
                r = int(mid_color[0] * (1 - blend) + end_color[0] * blend)
                g = int(mid_color[1] * (1 - blend) + end_color[1] * blend)
                b = int(mid_color[2] * (1 - blend) + end_color[2] * blend)
            
            # Add vertical gradient
            r = int(r * (1 - ratio * 0.3))
            g = int(g * (1 - ratio * 0.3))
            b = int(b * (1 - ratio * 0.3))
            
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        # Draw sprites
        self.stars.draw(self.screen)
        if self.planet:
            self.screen.blit(self.planet.image, self.planet.rect)
        self.obstacles.draw(self.screen)
        self.bullets.draw(self.screen)
        self.screen.blit(self.player.image, self.player.rect)
        
        # UI
        score_text = self.font_small.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        level_text = self.font_small.render(f"Level: {self.current_level}", True, CYAN)
        self.screen.blit(level_text, (10, 50))
        
        health_text = self.font_small.render(f"Health: {self.player.health}", True, GREEN)
        self.screen.blit(health_text, (10, 90))
        
        # Blaster capacity
        blasts_text = self.font_small.render(f"Blasts: {self.current_blasts}/{self.blaster_capacity}", True, YELLOW)
        self.screen.blit(blasts_text, (10, 130))
        
        # Health bar
        bar_width = 200 * SCALE
        bar_height = 20 * SCALE
        bar_x = SCREEN_WIDTH - bar_width - 10
        bar_y = 10
        pygame.draw.rect(self.screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        health_width = int(bar_width * (self.player.health / 100))
        pygame.draw.rect(self.screen, GREEN, (bar_x, bar_y, health_width, bar_height))
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        
        # Blaster capacity bar
        blast_bar_y = bar_y + bar_height + 5
        pygame.draw.rect(self.screen, (50, 50, 50), (bar_x, blast_bar_y, bar_width, bar_height))
        blast_width = int(bar_width * (self.current_blasts / self.blaster_capacity))
        pygame.draw.rect(self.screen, YELLOW, (bar_x, blast_bar_y, blast_width, bar_height))
        pygame.draw.rect(self.screen, WHITE, (bar_x, blast_bar_y, bar_width, bar_height), 2)
        
    
    def update_victory_animation(self):
        """Update victory animation frame"""
        self.victory_animation_frame += 1
        if self.victory_animation_frame >= 600:  # 10 seconds at 60 FPS
            self.victory_animation_complete = True
    
    def draw_victory_animation(self):
        """Draw victory animation: man landing ship and crowd cheering"""
        # Background - planet surface
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            # Ground color (brown/purple planet surface)
            r = int(60 + ratio * 20)
            g = int(30 + ratio * 10)
            b = int(40 + ratio * 15)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        frame = self.victory_animation_frame
        
        # Phase 1: Ship descending (frames 0-180)
        if frame < 180:
            ship_y = -100 + (frame / 180) * (SCREEN_HEIGHT - 200)
            ship_scale = 0.5 + (frame / 180) * 0.5
            # Draw ship landing
            if self.player:
                ship_img = pygame.transform.scale(self.player.original_image, 
                                                  (int(60 * ship_scale), int(80 * ship_scale)))
                ship_rect = ship_img.get_rect(center=(SCREEN_WIDTH // 2, ship_y))
                self.screen.blit(ship_img, ship_rect)
                
                # Landing exhaust
                exhaust_height = 20 + (180 - frame) * 0.3
                pygame.draw.ellipse(self.screen, ORANGE, 
                                   (SCREEN_WIDTH // 2 - 30, ship_y + 40, 60, exhaust_height))
                pygame.draw.ellipse(self.screen, YELLOW, 
                                   (SCREEN_WIDTH // 2 - 20, ship_y + 40, 40, exhaust_height * 0.7))
        
        # Phase 2: Ship landed, man exits (frames 180-300)
        elif frame < 300:
            ship_y = SCREEN_HEIGHT - 200
            ship_scale = 1.0
            if self.player:
                ship_img = pygame.transform.scale(self.player.original_image, 
                                                  (int(60 * ship_scale), int(80 * ship_scale)))
                ship_rect = ship_img.get_rect(center=(SCREEN_WIDTH // 2, ship_y))
                self.screen.blit(ship_img, ship_rect)
            
            # Man exiting ship (simple stick figure that grows)
            man_progress = (frame - 180) / 120
            man_x = SCREEN_WIDTH // 2
            man_y = ship_y + 50 + man_progress * 30
            
            # Draw man (simple figure)
            # Head
            pygame.draw.circle(self.screen, (255, 220, 177), (man_x, man_y), 8)
            # Body
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 8), (man_x, man_y + 25), 3)
            # Arms (waving)
            arm_angle = math.sin((frame - 180) * 0.2) * 30
            arm1_x = man_x + int(math.cos(math.radians(arm_angle)) * 12)
            arm1_y = man_y + 12 + int(math.sin(math.radians(arm_angle)) * 8)
            arm2_x = man_x - int(math.cos(math.radians(arm_angle)) * 12)
            arm2_y = man_y + 12 - int(math.sin(math.radians(arm_angle)) * 8)
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 12), (arm1_x, arm1_y), 2)
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 12), (arm2_x, arm2_y), 2)
            # Legs
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 25), (man_x - 8, man_y + 35), 2)
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 25), (man_x + 8, man_y + 35), 2)
        
        # Phase 3: Crowd appears and cheers (frames 300-600)
        else:
            ship_y = SCREEN_HEIGHT - 200
            if self.player:
                ship_img = pygame.transform.scale(self.player.original_image, 
                                                  (int(60 * 1.0), int(80 * 1.0)))
                ship_rect = ship_img.get_rect(center=(SCREEN_WIDTH // 2, ship_y))
                self.screen.blit(ship_img, ship_rect)
            
            # Man on ground
            man_x = SCREEN_WIDTH // 2
            man_y = SCREEN_HEIGHT - 150
            pygame.draw.circle(self.screen, (255, 220, 177), (man_x, man_y), 8)
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 8), (man_x, man_y + 25), 3)
            # Arms raised in victory
            arm_angle = math.sin(frame * 0.3) * 20 + 60
            arm1_x = man_x + int(math.cos(math.radians(arm_angle)) * 15)
            arm1_y = man_y + 10 - int(math.sin(math.radians(arm_angle)) * 10)
            arm2_x = man_x - int(math.cos(math.radians(arm_angle)) * 15)
            arm2_y = man_y + 10 - int(math.sin(math.radians(arm_angle)) * 10)
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 12), (arm1_x, arm1_y), 2)
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 12), (arm2_x, arm2_y), 2)
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 25), (man_x - 8, man_y + 35), 2)
            pygame.draw.line(self.screen, WHITE, (man_x, man_y + 25), (man_x + 8, man_y + 35), 2)
            
            # Draw crowd (simple people figures)
            crowd_progress = min(1.0, (frame - 300) / 150)  # Crowd appears over 2.5 seconds
            num_people = 12
            for i in range(num_people):
                person_x = (i + 1) * (SCREEN_WIDTH / (num_people + 1))
                person_y = SCREEN_HEIGHT - 100
                
                # Animate crowd appearing
                if i < int(crowd_progress * num_people):
                    # Person (simple stick figure)
                    # Head
                    head_color = (255, 220, 177) if i % 2 == 0 else (200, 180, 150)
                    pygame.draw.circle(self.screen, head_color, (int(person_x), int(person_y)), 6)
                    # Body
                    body_y_offset = math.sin(frame * 0.2 + i) * 2  # Slight bounce
                    pygame.draw.line(self.screen, WHITE, 
                                   (int(person_x), int(person_y + 6)), 
                                   (int(person_x), int(person_y + 18 + body_y_offset)), 2)
                    # Arms (cheering)
                    cheer_angle = math.sin(frame * 0.4 + i) * 40 + 45
                    arm1_x = int(person_x + math.cos(math.radians(cheer_angle)) * 10)
                    arm1_y = int(person_y + 10 + math.sin(math.radians(cheer_angle)) * 8)
                    arm2_x = int(person_x - math.cos(math.radians(cheer_angle)) * 10)
                    arm2_y = int(person_y + 10 - math.sin(math.radians(cheer_angle)) * 8)
                    pygame.draw.line(self.screen, WHITE, (int(person_x), int(person_y + 10)), 
                                   (arm1_x, arm1_y), 2)
                    pygame.draw.line(self.screen, WHITE, (int(person_x), int(person_y + 10)), 
                                   (arm2_x, arm2_y), 2)
                    # Legs
                    pygame.draw.line(self.screen, WHITE, 
                                   (int(person_x), int(person_y + 18 + body_y_offset)), 
                                   (int(person_x - 5), int(person_y + 28 + body_y_offset)), 2)
                    pygame.draw.line(self.screen, WHITE, 
                                   (int(person_x), int(person_y + 18 + body_y_offset)), 
                                   (int(person_x + 5), int(person_y + 28 + body_y_offset)), 2)
            
            # Victory text
            if frame > 350:
                alpha = min(255, int((frame - 350) / 50 * 255))
                victory_text = self.font_large.render("VICTORY!", True, YELLOW)
                victory_rect = victory_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
                self.screen.blit(victory_text, victory_rect)
                
                if frame > 400:
                    continue_text = self.font_small.render("Press ENTER to Continue Playing Level 10", True, CYAN)
                    continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
                    self.screen.blit(continue_text, continue_rect)
        
        # Confetti/particles
        if frame > 300:
            for i in range(20):
                confetti_x = (i * 27 + frame * 0.5) % SCREEN_WIDTH
                confetti_y = (frame - 300) * 2 + i * 10
                if confetti_y < SCREEN_HEIGHT:
                    confetti_color = random.choice([RED, YELLOW, GREEN, CYAN, ORANGE])
                    pygame.draw.circle(self.screen, confetti_color, (int(confetti_x), int(confetti_y)), 3)
    
    def draw_game_over(self):
        # Background
        for y in range(SCREEN_HEIGHT):
            ratio = y / SCREEN_HEIGHT
            r = int(DEEP_PURPLE[0] * (1 - ratio) + DARK_PURPLE[0] * ratio)
            g = int(DEEP_PURPLE[1] * (1 - ratio) + DARK_PURPLE[1] * ratio)
            b = int(DEEP_PURPLE[2] * (1 - ratio) + DARK_PURPLE[2] * ratio)
            pygame.draw.line(self.screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        self.stars.update()
        self.stars.draw(self.screen)
        
        game_over = self.font_large.render("GAME OVER", True, RED)
        game_over_rect = game_over.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        self.screen.blit(game_over, game_over_rect)
        
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, CYAN)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(score_text, score_rect)
        
        level_text = self.font_medium.render(f"Level Reached: {self.current_level}", True, YELLOW)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(level_text, level_rect)

if __name__ == "__main__":
    game = Game()
    game.run()
