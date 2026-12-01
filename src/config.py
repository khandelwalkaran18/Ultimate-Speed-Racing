"""
config.py - Game Configuration, Constants, and Settings
Defines screen parameters, color palette, physics defaults, lane layouts,
and sound presets for the Ultimate 2D Racing Game.
"""

import os

# Window and Display Settings
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 750
FPS = 60
TITLE = "ULTIMATE SPEED RACING"

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
HIGHSCORES_FILE = os.path.join(DATA_DIR, "highscores.json")

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Color Palette (RGB)
COLOR_BG_DARK = (15, 18, 28)
COLOR_BG_PANEL = (25, 30, 46)
COLOR_BG_CARD = (32, 38, 58)
COLOR_BG_CARD_HOVER = (45, 54, 82)
COLOR_BG_CARD_ACTIVE = (30, 60, 95)

# Neon Accent Colors
COLOR_NEON_CYAN = (0, 240, 255)
COLOR_NEON_YELLOW = (255, 220, 40)
COLOR_NEON_ORANGE = (255, 120, 20)
COLOR_NEON_RED = (255, 50, 70)
COLOR_NEON_GREEN = (50, 230, 120)
COLOR_NEON_PURPLE = (180, 70, 255)

# Road & Environment Colors
COLOR_ASPHALT = (40, 42, 50)
COLOR_ROAD_MARKING = (255, 255, 255)
COLOR_ROAD_DIVIDER = (255, 215, 0)
COLOR_CURB_RED = (220, 40, 40)
COLOR_CURB_WHITE = (245, 245, 245)
COLOR_GRASS_DARK = (28, 85, 45)
COLOR_GRASS_LIGHT = (35, 105, 55)
COLOR_GUARD_RAIL = (160, 165, 175)
COLOR_DIRT_SHOULDER = (90, 72, 54)

# UI Text Colors
COLOR_TEXT_WHITE = (250, 250, 252)
COLOR_TEXT_MUTED = (160, 170, 190)
COLOR_TEXT_DIM = (110, 120, 140)
COLOR_TEXT_GOLD = (255, 215, 60)

# Road Geometry
ROAD_WIDTH = 480
ROAD_LEFT = (SCREEN_WIDTH - ROAD_WIDTH) // 2  # 260
ROAD_RIGHT = ROAD_LEFT + ROAD_WIDTH            # 740
ROAD_CENTER_X = SCREEN_WIDTH // 2              # 500

NUM_LANES = 4
LANE_WIDTH = ROAD_WIDTH // NUM_LANES           # 120 px
# Lane center X positions:
# Lane 0: 260 + 60 = 320
# Lane 1: 260 + 180 = 440
# Lane 2: 260 + 300 = 560
# Lane 3: 260 + 420 = 680
LANE_CENTERS = [ROAD_LEFT + LANE_WIDTH * i + LANE_WIDTH // 2 for i in range(NUM_LANES)]

# Gameplay Physics & Difficulty Dynamics
INITIAL_ROAD_SPEED = 12.0      # Base scrolling speed (km/h scale factor)
MAX_ROAD_SPEED = 32.0          # Max world speed cap
PLAYER_DEFAULT_Y = 560         # Screen Y position where player sits
MIN_PLAYER_Y = 220             # Farthest forward player can push
MAX_PLAYER_Y = 650             # Farthest back player can drift

# Traffic Spawning
INITIAL_SPAWN_INTERVAL = 110   # Frames between enemy spawns (~1.8 seconds)
MIN_SPAWN_INTERVAL = 45        # Max density spawn interval (~0.75 seconds)
SPAWN_DIFFICULTY_RATE = 0.0004 # Rate at which interval shrinks per frame

# Scoring
BASE_SCORE_RATE = 1.0          # Points gained per frame
DISTANCE_SCORE_FACTOR = 0.1    # Points gained per meter
NEAR_MISS_BONUS = 250          # Points awarded for close overtakes
NEAR_MISS_DISTANCE = 35        # Pixel threshold for near-miss
COMBO_TIMEOUT = 120            # Frames before near-miss combo resets (2 seconds)
