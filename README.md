# Two-Player Chess Application

## Project Overview
A two-player chess application built with Python and PyQt5. Features complete chess game logic with automatic board flipping after each move, allowing both players to experience the game from their perspective.

## Requirements
- Python 3.6+
- PyQt5 5.15.0+
- Debian/Ubuntu system (for .deb packaging)

## Installation

### From Source
```bash
cd qwen
pip install -r requirements.txt
python3 -m src
```

### From .deb Package
```bash
sudo dpkg -i twoplayer-chess_1.0.0-1_all.deb
twoplayer-chess
```

## Building the .deb Package

### Prerequisites
```bash
sudo apt-get install build-essential debhelper python3-all python3-setuptools python3-pyqt5 dh-python
```

### Build Steps
```bash
cd qwen
dpkg-buildpackage -us -uc -b
```

The .deb file will be created in the parent directory.

## Features

- **Complete Chess Logic**: Full implementation of standard chess rules
  - All piece movements (Pawn, Rook, Knight, Bishop, Queen, King)
  - Capture mechanics
  - Move validation

- **Board Flipping**: Automatic 180-degree rotation after each move
  - Keeps current board position intact
  - Switches player perspective
  - Automatically changes whose turn it is

- **User-Friendly GUI**
  - Click-to-select piece movement
  - Visual highlighting of selected pieces
  - Valid move indicators
  - Move history display
  - Current player indicator

- **Game Management**
  - Manual board flip button
  - New game option
  - Move history tracking

## Game Instructions

1. **Starting the Game**: White moves first from the bottom of the board
2. **Making Moves**: Click a piece to select it, then click a valid destination
3. **Board Flipping**: After each move, the board automatically flips 180 degrees
4. **Player Switch**: The move indicator changes to show whose turn it is
5. **New Game**: Use the "New Game" button to reset

## Architecture

- `src/chess_engine.py`: Core chess logic and board management
- `src/gui.py`: PyQt5 GUI implementation
- `src/__main__.py`: Application entry point
- `debian/`: Debian packaging configuration

## License
MIT License - See debian/copyright for details

## Author
Chess Dev <dev@chess.local>
