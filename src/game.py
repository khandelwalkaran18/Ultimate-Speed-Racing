"""
game.py - Core Engine, State Machine, and Master Loop
Coordinates initialization, input dispatch, physics updates, rendering pipeline,
and seamless state transitions for Ultimate Speed Racing.
"""

import sys
import pygame
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from src.sound import SoundManager
from src.leaderboard import Leaderboard
from src.road import Road
from src.player import Player
from src.traffic import EnemyTraffic
from src.score import ScoreManager
from src.ui import HUD
from src.menu import MenuManager


# Game State Constants
STATE_MENU = "MENU"
STATE_VEHICLE_SELECT = "VEHICLE_SELECT"
STATE_PLAYING = "PLAYING"
STATE_PAUSED = "PAUSED"
STATE_GAME_OVER = "GAME_OVER"
STATE_HIGHSCORES = "HIGHSCORES"
STATE_INSTRUCTIONS = "INSTRUCTIONS"


class Game:
    """Master game controller implementing the complete 2D racing engine."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)

        # Main Display Surface
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.is_running = True
        self.state = STATE_MENU

        # Load Safe System Fonts with fallback
        self.fonts = self._init_fonts()

        # Core Subsystems
        self.sound = SoundManager()
        self.leaderboard = Leaderboard()
        self.menu = MenuManager(self.fonts, self.sound, self.leaderboard)
        self.hud = HUD(self.fonts)

        # Racing Gameplay Entities
        self.road = Road()
        self.player = Player(self.menu.selected_vehicle_id)
        self.traffic = EnemyTraffic()
        self.score = ScoreManager()

        # Game Over Statistics Cache
        self.last_game_stats = {}

        # Start ambient menu music
        self.sound.start_music()

    def _init_fonts(self):
        """Loads clean system fonts with safe fallbacks."""
        font_names = ["segoeui", "helvetica", "arial", "dejavusans", None]
        selected_font = None
        for name in font_names:
            try:
                test = pygame.font.SysFont(name, 16)
                if test:
                    selected_font = name
                    break
            except Exception:
                continue

        def make_font(size, bold=False):
            try:
                return pygame.font.SysFont(selected_font, size, bold=bold)
            except Exception:
                return pygame.font.Font(None, size)

        return {
            "title_large": make_font(46, bold=True),
            "title_medium": make_font(32, bold=True),
            "subtitle": make_font(18, bold=True),
            "btn": make_font(18, bold=True),
            "input": make_font(20, bold=True),
            "card_title": make_font(16, bold=True),
            "hud_val": make_font(24, bold=True),
            "speed_gauge": make_font(36, bold=True),
            "small": make_font(13, bold=False),
            "small_bold": make_font(14, bold=True)
        }

    def start_race(self):
        """Initializes a fresh race session with the currently selected vehicle."""
        # Update player vehicle to match selected model
        self.player.load_vehicle(self.menu.selected_vehicle_id)

        # Reset road, traffic, and score metrics
        self.road = Road()
        self.traffic.reset()
        self.score.reset()

        # Sound transitions
        self.sound.start_engine_sound()
        self.sound.start_music()

        # Transition state
        self.state = STATE_PLAYING

    def trigger_game_over(self):
        """Handles collision, computes records, saves leaderboard, and triggers game over screen."""
        # 1. Visual & Audio Impact
        self.player.trigger_crash_particles()
        self.sound.play("crash")
        self.sound.stop_engine_sound()

        # 2. Record High Score in Persistent Leaderboard
        username = self.menu.get_username()
        final_score = self.score.get_display_score()
        vehicle_name = self.player.name
        dist_str = self.score.get_display_distance()

        record_info = self.leaderboard.add_score(username, final_score, vehicle_name, dist_str)

        # 3. Cache Statistics for Game Over Screen
        self.last_game_stats = {
            "username": username,
            "vehicle": vehicle_name,
            "score": final_score,
            "distance": dist_str,
            "highest_score": self.leaderboard.get_highest_score(),
            "is_personal_best": record_info["is_personal_best"],
            "is_new_high": record_info["is_new_high"],
            "rank": record_info["rank"]
        }

        # Play celebration fanfare on high scores
        if record_info["is_new_high"] or record_info["is_personal_best"]:
            self.sound.play("highscore")

        self.state = STATE_GAME_OVER

    def run(self):
        """Main game loop executing at 60 FPS."""
        while self.is_running:
            self._handle_events()
            self._update()
            self._render()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

    def _handle_events(self):
        """Dispatches global and state-specific events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
                return

            # Global Mute Shortcut: 'M'
            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                muted = self.sound.toggle_mute()
                # Sync menu button text
                mute_str = "AUDIO: OFF" if muted else "AUDIO: ON"
                if "audio" in self.menu.main_buttons:
                    self.menu.main_buttons["audio"].text = mute_str
                if "audio" in self.menu.pause_buttons:
                    self.menu.pause_buttons["audio"].text = mute_str

            # ==========================
            # STATE: PLAYING
            # ==========================
            if self.state == STATE_PLAYING:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.state = STATE_PAUSED
                        self.sound.stop_engine_sound()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = STATE_PAUSED
                        self.sound.stop_engine_sound()

            # ==========================
            # STATE: PAUSED
            # ==========================
            elif self.state == STATE_PAUSED:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.state = STATE_PLAYING
                    self.sound.start_engine_sound()
                else:
                    action = self.menu.handle_pause_events(event)
                    if action == "resume":
                        self.state = STATE_PLAYING
                        self.sound.start_engine_sound()
                    elif action == "restart":
                        self.start_race()
                    elif action == "menu":
                        self.state = STATE_MENU
                        self.sound.start_music()

            # ==========================
            # STATE: MAIN MENU
            # ==========================
            elif self.state == STATE_MENU:
                action = self.menu.handle_main_menu_events(event)
                if action == "start":
                    self.start_race()
                elif action == "vehicles":
                    self.state = STATE_VEHICLE_SELECT
                elif action == "highscores":
                    self.state = STATE_HIGHSCORES
                elif action == "instructions":
                    self.state = STATE_INSTRUCTIONS
                elif action == "exit":
                    self.is_running = False

            # ==========================
            # STATE: VEHICLE SELECT
            # ==========================
            elif self.state == STATE_VEHICLE_SELECT:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = STATE_MENU
                else:
                    action = self.menu.handle_vehicle_select_events(event)
                    if action == "confirm":
                        self.start_race()
                    elif action == "back":
                        self.state = STATE_MENU

            # ==========================
            # STATE: HIGH SCORES
            # ==========================
            elif self.state == STATE_HIGHSCORES:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = STATE_MENU
                else:
                    action = self.menu.handle_highscores_events(event)
                    if action == "back":
                        self.state = STATE_MENU

            # ==========================
            # STATE: INSTRUCTIONS
            # ==========================
            elif self.state == STATE_INSTRUCTIONS:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = STATE_MENU
                else:
                    action = self.menu.handle_instructions_events(event)
                    if action == "back":
                        self.state = STATE_MENU

            # ==========================
            # STATE: GAME OVER
            # ==========================
            elif self.state == STATE_GAME_OVER:
                action = self.menu.handle_game_over_events(event)
                if action == "restart":
                    self.start_race()
                elif action == "leaderboard":
                    self.state = STATE_HIGHSCORES
                elif action == "menu":
                    self.state = STATE_MENU
                    self.sound.start_music()

    def _update(self):
        """Updates game simulation physics when actively racing."""
        if self.state == STATE_PLAYING:
            keys = pygame.key.get_pressed()
            self.player.handle_input(keys)
            self.player.update(self.road, self.sound)

            # Road scrolls at player's speed
            self.road.update(self.player.speed)

            # Traffic autonomous movement and collision detection
            collided, obstacle = self.traffic.update(self.player, self.sound, self.score)

            # Live score tracking
            self.score.update(self.player.speed, self.player.x, self.player.y)

            # Handle Collision
            if collided:
                self.trigger_game_over()

        elif self.state == STATE_GAME_OVER:
            # Let remaining crash smoke particles finish their animation
            for p in self.player.particles:
                p.update()
            self.player.particles = [p for p in self.player.particles if p.life > 0]

    def _render(self):
        """Renders scene graphics based on active state."""
        if self.state == STATE_PLAYING:
            # 1. Road & Scenery
            self.road.draw(self.screen)
            # 2. Highway Obstacle Traffic
            self.traffic.draw(self.screen)
            # 3. Player Vehicle & Particles
            self.player.draw(self.screen)
            # 4. Heads-Up Display
            self.hud.draw(self.screen, self.player, self.score, self.traffic, self.sound)

        elif self.state == STATE_PAUSED:
            # Draw frozen race scene behind frosted glass overlay
            self.road.draw(self.screen)
            self.traffic.draw(self.screen)
            self.player.draw(self.screen)
            self.hud.draw(self.screen, self.player, self.score, self.traffic, self.sound)
            self.menu.draw_pause_overlay(self.screen)

        elif self.state == STATE_GAME_OVER:
            # Draw crash scene behind game over banner
            self.road.draw(self.screen)
            self.traffic.draw(self.screen)
            self.player.draw(self.screen)
            self.menu.draw_game_over(self.screen, self.last_game_stats)

        elif self.state == STATE_MENU:
            self.menu.draw_main_menu(self.screen)

        elif self.state == STATE_VEHICLE_SELECT:
            self.menu.draw_vehicle_select(self.screen)

        elif self.state == STATE_HIGHSCORES:
            self.menu.draw_highscores(self.screen)

        elif self.state == STATE_INSTRUCTIONS:
            self.menu.draw_instructions(self.screen)

        # Push frame to display
        pygame.display.flip()
