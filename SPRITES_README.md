# Sprite Images Required for Rocket Rage

The game will look for sprite images in the `sprites/` directory. If images are not found, it will fall back to programmatic generation.

## Required Sprite Files

Place all sprite images in a folder named `sprites/` in the same directory as `main.py`.

### Ship Sprites (Required: 4 images)
- **ship_0.png** - Blue/Orange blocky ship (recommended size: 80x100 pixels)
- **ship_1.png** - Yellow/Silver fighter ship (recommended size: 80x100 pixels)
- **ship_2.png** - Yellow/Grey/Green modular ship (recommended size: 80x100 pixels)
- **ship_3.png** - Orange/Blue sleek ship (recommended size: 80x100 pixels)

**Design Notes:**
- Ships should be viewed from top-down perspective
- Point upward (nose at top)
- Transparent background (PNG with alpha channel)
- Colorful, cartoon-style matching the game's aesthetic

### Exhaust Trail (Required: 1 image)
- **exhaust.png** - Blue glowing exhaust trail (recommended size: 30x50 pixels)
  - Should be a flame/plume shape pointing downward
  - Blue/cyan colors with glow effect
  - Transparent background

### Obstacle Sprites (Required: 2 images)
- **asteroid.png** - Rocky asteroid (recommended size: 40x40 pixels, will be scaled)
  - Irregular, rocky appearance
  - Grey/brown colors
  - Transparent background

- **meteor.png** - Fiery meteor (recommended size: 50x50 pixels, will be scaled)
  - Fireball with trailing flame
  - Red/orange/yellow colors
  - Transparent background

### Star Sprites (Optional: 3 images)
- **star_white.png** - White star sparkle (recommended size: 16x16 pixels)
- **star_blue.png** - Blue star sparkle (recommended size: 16x16 pixels)
- **star_purple.png** - Purple star sparkle (recommended size: 16x16 pixels)

**Note:** Stars are optional - the game will generate them if images aren't found.

## Image Format Requirements

- **Format:** PNG with transparency (alpha channel)
- **Color Mode:** RGB or RGBA
- **Background:** Transparent
- **Style:** Colorful, cartoon-style matching the space theme

## Directory Structure

```
RocketRage/
├── main.py
├── sprites/
│   ├── ship_0.png
│   ├── ship_1.png
│   ├── ship_2.png
│   ├── ship_3.png
│   ├── exhaust.png
│   ├── asteroid.png
│   ├── meteor.png
│   ├── star_white.png (optional)
│   ├── star_blue.png (optional)
│   └── star_purple.png (optional)
└── SPRITES_README.md
```

## Where to Get Sprites

You can:
1. Create them yourself using image editing software (GIMP, Photoshop, etc.)
2. Use free sprite resources from sites like:
   - OpenGameArt.org
   - Itch.io (free game assets)
   - Kenney.nl (free game assets)
3. Use AI image generators to create sprites
4. Commission an artist

## Testing

The game will work without sprite images (using fallback generation), but will look much better with proper sprite images. If you add images, make sure they're in the `sprites/` folder with the exact filenames listed above.


