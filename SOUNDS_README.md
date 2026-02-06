# Sound Files for Rocket Rage

The game supports music and sound effects. Place audio files in the `sounds/` directory.

## Required Sound Files

### Music (Optional)
- **music.mp3** or **music.ogg** - Background music that loops during gameplay
  - Recommended: Upbeat, space-themed music
  - Format: MP3 or OGG

### Sound Effects (Optional)
- **shoot.wav** - Sound when player shoots
  - Recommended: Laser/beam sound
  - Format: WAV

- **explosion.wav** - Sound when obstacles are destroyed or player is hit
  - Recommended: Explosion or impact sound
  - Format: WAV

- **level_complete.wav** - Sound when level is completed
  - Recommended: Success/victory sound
  - Format: WAV

## Directory Structure

```
RocketRage/
├── main.py
├── sounds/
│   ├── music.mp3 (or music.ogg)
│   ├── shoot.wav
│   ├── explosion.wav
│   └── level_complete.wav
└── SOUNDS_README.md
```

## Where to Get Sounds

You can:
1. Use free sound resources from sites like:
   - Freesound.org
   - OpenGameArt.org
   - Zapsplat.com
   - Incompetech.com (for music)
2. Create your own sounds
3. Use royalty-free music libraries

## Note

The game will work perfectly fine without any sound files. If sound files are not found, the game simply won't play audio. You can toggle music and sound effects on/off in the Settings menu.


