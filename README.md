# ULTIMATE SPEED RACING — 2D Python Racing Game

A complete, high-octane 2D endless highway racing game built from the ground up using **Python 3** and **Pygame**. Features an arcade-realistic physics engine, procedural graphics rendering, procedural audio synthesis (zero external asset loading failure risks), a persistent JSON high-score leaderboard, 5 distinct vehicles with unique performance profiles, dynamic highway traffic, near-miss combo overtakes, and an interactive modern UI.

---

## 📁 Project Folder Structure

```
c:\VOXShield AI\
├── data/
│   └── highscores.json       # Persistent JSON leaderboard storage (Top 5 & all-time)
├── src/
│   ├── __init__.py           # Package marker
│   ├── config.py             # Display resolution, colors, physics rates, lane layout
│   ├── sound.py              # Procedural SoundManager (engine, crash, skid, chime, BGM)
│   ├── vehicles.py           # Specifications & procedural vector drawings for 5 vehicles & traffic
│   ├── road.py               # Scrolling highway, lane dashes, curbs, guardrails, roadside scenery
│   ├── player.py             # Player controls, lateral steering tilt, tire skids, exhaust smoke
│   ├── traffic.py            # EnemyTraffic AI spawner, lane distributions, near-miss detection
│   ├── score.py              # ScoreManager, distance tracking, speed bonus, combo multiplier
│   ├── leaderboard.py        # Leaderboard JSON loader/saver, sorting, personal best checks
│   ├── ui.py                 # Interactive Buttons, TextInput, VehicleCards, StatBars, HUD
│   ├── menu.py               # Main Menu, Vehicle Select, High Scores, Instructions, Pause, Game Over
│   └── game.py               # Core Game engine, state machine, event loop, renderer
├── main.py                   # Game launch entry point
├── requirements.txt          # Python library dependencies
└── README.md                 # Documentation, instructions & modding guide
```

---

## 🚀 1. Installation Instructions

### Prerequisites
- Python 3.9, 3.10, 3.11, 3.12, 3.13, or 3.14 installed on your computer.
- Python pip package manager.

### Installing Pygame & Dependencies
Open your terminal (PowerShell, Command Prompt, or Bash) and run:

```bash
# Recommended: installs Pygame Community Edition (supports all modern Python versions including 3.13/3.14)
pip install pygame-ce numpy

# Or install via requirements.txt
pip install -r requirements.txt
```

> **Note:** On older Python versions (3.9 - 3.12), standard `pip install pygame` also works seamlessly. Both provide identical APIs under `import pygame`.

---

## 🎮 2. How to Run the Game in VS Code

1. Open **Visual Studio Code**.
2. Go to **File -> Open Folder...** and select the folder `C:\VOXShield AI`.
3. In the left file explorer sidebar, click on `main.py` to open it.
4. Make sure your Python interpreter is selected in the bottom-right status bar of VS Code (Python 3.x).
5. Launch the game using either of these methods:
   - **Method A:** Press `F5` (or `Ctrl + F5` to run without debugging).
   - **Method B:** Click the **Play button ▶** in the upper-right corner of the editor.
   - **Method C:** Open the integrated terminal (`Ctrl + \``) and type:
     ```bash
     python main.py
     ```

---

## 🕹️ 3. Game Controls

| Key | Action |
| :--- | :--- |
| **UP Arrow / W** | Accelerate & Push Forward |
| **DOWN Arrow / S** | Brake Hard & Drift Backward |
| **LEFT Arrow / A** | Steer Left (with dynamic steering tilt) |
| **RIGHT Arrow / D** | Steer Right (with dynamic steering tilt) |
| **SPACEBAR** | Pause / Resume Race |
| **ESCAPE** | Return to Menu / Pause |
| **M** | Instant Sound Mute / Unmute Toggle |

---

## 🏎️ 4. Vehicle Roster & Specifications

| Vehicle | Class | Max Speed | Acceleration | Handling | Braking | Difficulty |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Normal Sports Car** | Street Class | 24.0 (~228 km/h) | 0.18 | 5.4 | 0.36 | **Easy** (1/5) |
| **Heavy Hauler Truck**| Heavy Commercial | 18.5 (~175 km/h) | 0.11 | 3.8 | 0.22 | **Medium** (3/5) |
| **Lightning Superbike**| Racing Two-Wheeler | 28.0 (~266 km/h) | 0.32 | 7.6 | 0.50 | **Hard** (4/5) |
| **Bugatti Hypercar** | Hypercar Elite | 35.0 (~332 km/h) | 0.28 | 6.2 | 0.42 | **Expert** (5/5) |
| **Ferrari Scuderia** | Supercar Exotic | 32.5 (~308 km/h) | 0.30 | 6.8 | 0.46 | **Expert** (5/5) |

- **Bugatti & Ferrari** feature extreme top speeds and active aerodynamics.
- **Lightning Superbike** has an ultra-narrow silhouette, allowing skilled players to weave between tight lanes.
- **Truck** has heavy momentum and wide lane presence, offering an exciting heavy vehicle challenge.

---

## 🏆 5. High Score & Leaderboard System

- All player scores, usernames, selected vehicle, and distances are saved to `data/highscores.json`.
- The top 5 high scores are ranked and displayed in the **HIGH SCORES** screen with Gold, Silver, and Bronze badges.
- Records persist permanently after closing and reopening the game.
- The game automatically tracks your **Personal Best** by username and celebrates with a victory fanfare when you set a new record.

---

## ⚙️ 6. Important Classes & Architecture

| Class | Module | Responsibility |
| :--- | :--- | :--- |
| `Game` | `src/game.py` | Master game loop, 60 FPS clock, master event routing, and state machine (`MENU`, `VEHICLE_SELECT`, `PLAYING`, `PAUSED`, `GAME_OVER`, `HIGHSCORES`, `INSTRUCTIONS`). |
| `Player` | `src/player.py` | Vehicle physics, acceleration, rolling drag, lateral steering tilt, tire skid marks, exhaust smoke particles, and fair inset collision hitboxes. |
| `Road` | `src/road.py` | Scrolling highway lanes, dashed lane markings, yellow dividers, red/white curbs, steel guardrails, and procedural roadside scenery (trees, streetlamps, signs). |
| `EnemyTraffic` | `src/traffic.py` | Autonomous traffic spawner across 4 lanes, obstacle speed variance, progressive difficulty scaling, and near-miss overtake detectors. |
| `ScoreManager` | `src/score.py` | Real-time score calculation, speed multipliers, distance tracking, near-miss bonuses (+250 pts), and combo chaining (up to 5x). |
| `Leaderboard` | `src/leaderboard.py` | JSON loading, saving, sorting, rank determination, all-time high tracking, and personal best tracking. |
| `MenuManager` | `src/menu.py` | UI layout coordination for Start Menu, Vehicle Selection Cards, High Scores Table, Instructions Guide, Pause Overlay, and Game Over Screen. |
| `SoundManager` | `src/sound.py` | Procedural 16-bit PCM sound synthesis (engine pitch modulation, crash explosion, tire screech, button blips, fanfare, synthwave BGM) with zero external asset loading risk. |
| `Button` & `TextInput` | `src/ui.py` | Interactive UI elements: smooth hover animations, neon borders, interactive text typing for usernames, and speedometer HUD gauge. |

---

## 🔧 7. Modifying Vehicle Speed & Game Difficulty

All parameters can be customized easily:

### 1. Adjusting Vehicle Speeds & Handling
Open `src/vehicles.py` and modify the values in `VEHICLE_CONFIGS`:

```python
# In src/vehicles.py:
"bugatti": {
    "max_speed": 40.0,       # Increase top speed (default: 35.0)
    "acceleration": 0.35,    # Increase pickup rate (default: 0.28)
    "handling": 7.0,         # Increase steering agility (default: 6.2)
    "braking": 0.50,         # Increase brake strength (default: 0.42)
}
```

### 2. Adjusting Traffic Density & Difficulty Scaling
Open `src/config.py`:

```python
# In src/config.py:
INITIAL_SPAWN_INTERVAL = 110   # Frames between traffic spawns (lower = more cars)
MIN_SPAWN_INTERVAL = 45        # Maximum traffic density limit (lower = more traffic)
SPAWN_DIFFICULTY_RATE = 0.0004 # Rate at which difficulty rises over distance
NEAR_MISS_BONUS = 250          # Points awarded for near miss overtakes
```
