# Tetris

A classic **Tetris** implementation in **Python** using **Tkinter** for the GUI.

## Features

- All 7 standard Tetromino shapes with rotation and wall kicks
- Hold piece functionality
- Next piece preview
- Soft drop and hard drop
- Scoring system with line clears and level progression
- Pause and restart functionality
- Retro-style block visuals, no external dependencies

## Controls

| Key        | Action           |
|------------|------------------|
| Left/Right | Move piece left/right |
| Up or Z    | Rotate piece clockwise |
| Down       | Soft drop (move down faster) |
| Space      | Hard drop (drop instantly) |
| C          | Hold current piece |
| P          | Pause/resume game |
| R          | Restart game |

## Installation & Running

1. Ensure you have Python 3.x installed (Tkinter usually included).
2. Save the game code as `tetris.py`.
3. Run the game:
   ```bash
   python tetris.py

## Gameplay

The goal is to complete horizontal lines by correctly positioning and rotating the falling tetrominoes. Completed lines disappear, earning points and increasing the game level, which speeds up the falling pieces. The game ends when new pieces can no longer spawn.

## Credits

Created by Soham Raut. Inspired by the original Tetris game and implemented with Tkinter for a retro feel.