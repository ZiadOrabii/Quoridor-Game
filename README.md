# Quoridor CSE472s

## Game Description

A two-player strategy board game inspired by Quoridor, built with Python and Pygame. Players race their pawns to the opposite side of a 9 x 9 board while placing walls to block their opponent's path.

The game supports:

- Human vs Human play
- Human vs Computer play with Easy, Medium, and Hard AI difficulties
- Pawn movement, wall placement, undo, and redo
- A graphical Pygame interface with move and wall-placement previews

## Screenshots

![Main menu screenshot](./screenshots/main-menu.png)

![Gameplay screenshot](./screenshots/gameplay.png)

![AI difficulty selection screenshot](./screenshots/difficulty-menu.png)

## Installation and Running Instructions

### Prerequisites

- Python 3 with `pip`
- Git

### 1. Clone the repository

```bash
git clone https://github.com/ZiadOrabii/Quoridor-Game.git
cd Quoridor-Game
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r exe/requirements.txt
```

### 4. Run the game

```bash
python src/main.py
```

### Standalone Windows Executable

To play on Windows without installing Python, double-click `exe/Quoridor.exe`.

## Running Tests

From the project root, run the unit and integration test suite:

```bash
python -m unittest discover -s tests -t . -v
```

## Controls

| Input | Action |
| --- | --- |
| Left mouse button | Select menu options, select a pawn, move a pawn, or place a wall |
| Mouse movement | Preview valid pawn moves or wall placement |
| `M` | Switch to move mode |
| `H` | Switch to horizontal wall mode |
| `V` | Switch to vertical wall mode |
| `R` | Reset the current game |
| `U` | Undo the last move |
| `Y` | Redo the last undone move |
| `Esc` | Return to the main menu or close the difficulty menu |
| Reset button | Reset the current game |

Gamepad controls are not currently supported.

## Demo Video

[Watch the Quoridor demo video](https://drive.google.com/drive/folders/1OzhGOTAu7MfK7y7DCWEjLg2Ld_-FmFyB)