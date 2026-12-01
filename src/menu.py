"""
menu.py - Screen Flow and Menu Interface Manager
Renders and coordinates Main Menu, Vehicle Selection, High Scores Leaderboard,
Instructions, Settings, Pause Overlay, and Game Over screens.
"""

import math
import pygame
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    COLOR_BG_DARK, COLOR_BG_PANEL, COLOR_BG_CARD, COLOR_BG_CARD_HOVER,
    COLOR_NEON_CYAN, COLOR_NEON_YELLOW, COLOR_NEON_ORANGE, COLOR_NEON_RED, COLOR_NEON_GREEN,
    COLOR_TEXT_WHITE, COLOR_TEXT_MUTED, COLOR_TEXT_DIM, COLOR_TEXT_GOLD
)
from src.vehicles import VEHICLE_CONFIGS
from src.ui import Button, TextInput, VehicleCard


class MenuManager:
    """Coordinates all game menus, interfaces, screen transitions, and user forms."""

    def __init__(self, fonts, sound_manager, leaderboard):
        self.fonts = fonts
        self.sound = sound_manager
        self.leaderboard = leaderboard
        self.anim_tick = 0

        # Username Input
        box_w, box_h = 280, 46
        box_x = (SCREEN_WIDTH - box_w) // 2
        box_y = 230
        self.username_input = TextInput(
            (box_x, box_y, box_w, box_h),
            self.fonts["input"],
            placeholder="ENTER RACER NAME...",
            max_len=14,
            sound_manager=self.sound
        )

        # Selected vehicle tracking
        self.selected_vehicle_id = "sports_car"

        # Build UI screens
        self._init_main_menu()
        self._init_vehicle_select()
        self._init_highscores_menu()
        self._init_instructions_menu()
        self._init_pause_menu()
        self._init_game_over_menu()

    def get_username(self):
        """Returns valid username or fallback."""
        name = self.username_input.text.strip()
        return name if name else "Racer1"

    def _init_main_menu(self):
        """Builds buttons for the Start Screen."""
        btn_w, btn_h = 260, 44
        btn_x = (SCREEN_WIDTH - btn_w) // 2
        start_y = 310
        gap = 56

        self.main_buttons = {
            "start": Button((btn_x, start_y, btn_w, btn_h), "START RACE", self.fonts["btn"],
                            border_color=COLOR_NEON_GREEN, sound_manager=self.sound),
            "vehicles": Button((btn_x, start_y + gap, btn_w, btn_h), "SELECT VEHICLE", self.fonts["btn"],
                               border_color=COLOR_NEON_CYAN, sound_manager=self.sound),
            "highscores": Button((btn_x, start_y + gap * 2, btn_w, btn_h), "HIGH SCORES", self.fonts["btn"],
                                 border_color=COLOR_NEON_YELLOW, sound_manager=self.sound),
            "instructions": Button((btn_x, start_y + gap * 3, btn_w, btn_h), "INSTRUCTIONS", self.fonts["btn"],
                                   border_color=COLOR_NEON_ORANGE, sound_manager=self.sound),
            "audio": Button((btn_x, start_y + gap * 4, btn_w, btn_h), "AUDIO: ON", self.fonts["btn"],
                            border_color=(120, 140, 180), sound_manager=self.sound),
            "exit": Button((btn_x, start_y + gap * 5, btn_w, btn_h), "EXIT GAME", self.fonts["btn"],
                           border_color=COLOR_NEON_RED, sound_manager=self.sound)
        }

    def _init_vehicle_select(self):
        """Builds 5 vehicle cards for the Vehicle Selection Screen."""
        self.vehicle_cards = []
        card_w, card_h = 175, 360
        total_w = card_w * 5 + 16 * 4
        start_x = (SCREEN_WIDTH - total_w) // 2
        card_y = 170

        ordered_keys = ["sports_car", "truck", "bike", "bugatti", "ferrari"]
        for idx, key in enumerate(ordered_keys):
            cfg = VEHICLE_CONFIGS[key]
            rx = start_x + idx * (card_w + 16)
            card = VehicleCard((rx, card_y, card_w, card_h), cfg, self.fonts, self.sound)
            if key == self.selected_vehicle_id:
                card.is_selected = True
            self.vehicle_cards.append(card)

        # Vehicle select bottom buttons
        self.vehicle_select_buttons = {
            "confirm": Button((SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT - 90, 200, 48), "CONFIRM & PLAY",
                              self.fonts["btn"], border_color=COLOR_NEON_GREEN, sound_manager=self.sound),
            "back": Button((SCREEN_WIDTH // 2 + 20, SCREEN_HEIGHT - 90, 200, 48), "BACK TO MENU",
                           self.fonts["btn"], border_color=(140, 150, 170), sound_manager=self.sound)
        }

    def _init_highscores_menu(self):
        """Builds back button for Leaderboard screen."""
        self.highscore_buttons = {
            "back": Button((SCREEN_WIDTH // 2 - 110, SCREEN_HEIGHT - 90, 220, 48), "BACK TO MENU",
                           self.fonts["btn"], border_color=COLOR_NEON_CYAN, sound_manager=self.sound)
        }

    def _init_instructions_menu(self):
        """Builds back button for Instructions screen."""
        self.instructions_buttons = {
            "back": Button((SCREEN_WIDTH // 2 - 110, SCREEN_HEIGHT - 90, 220, 48), "BACK TO MENU",
                           self.fonts["btn"], border_color=COLOR_NEON_CYAN, sound_manager=self.sound)
        }

    def _init_pause_menu(self):
        """Builds buttons for the Pause overlay."""
        btn_w, btn_h = 240, 46
        bx = (SCREEN_WIDTH - btn_w) // 2
        by = 280
        gap = 60

        self.pause_buttons = {
            "resume": Button((bx, by, btn_w, btn_h), "RESUME RACE", self.fonts["btn"],
                             border_color=COLOR_NEON_GREEN, sound_manager=self.sound),
            "restart": Button((bx, by + gap, btn_w, btn_h), "RESTART", self.fonts["btn"],
                              border_color=COLOR_NEON_YELLOW, sound_manager=self.sound),
            "audio": Button((bx, by + gap * 2, btn_w, btn_h), "AUDIO: ON", self.fonts["btn"],
                            border_color=(120, 140, 180), sound_manager=self.sound),
            "menu": Button((bx, by + gap * 3, btn_w, btn_h), "MAIN MENU", self.fonts["btn"],
                           border_color=COLOR_NEON_CYAN, sound_manager=self.sound)
        }

    def _init_game_over_menu(self):
        """Builds buttons for the Game Over screen."""
        btn_w, btn_h = 220, 48
        by = SCREEN_HEIGHT - 110
        gap = 240
        start_x = (SCREEN_WIDTH - (gap * 2 + btn_w)) // 2

        self.game_over_buttons = {
            "restart": Button((start_x, by, btn_w, btn_h), "PLAY AGAIN", self.fonts["btn"],
                              border_color=COLOR_NEON_GREEN, sound_manager=self.sound),
            "leaderboard": Button((start_x + gap, by, btn_w, btn_h), "HIGH SCORES", self.fonts["btn"],
                                  border_color=COLOR_NEON_YELLOW, sound_manager=self.sound),
            "menu": Button((start_x + gap * 2, by, btn_w, btn_h), "MAIN MENU", self.fonts["btn"],
                           border_color=COLOR_NEON_CYAN, sound_manager=self.sound)
        }

    # ==========================
    # 1. MAIN MENU DRAW & EVENTS
    # ==========================
    def handle_main_menu_events(self, event):
        """Processes events on Start Screen. Returns state transition string or None."""
        self.username_input.handle_event(event)

        for action, btn in self.main_buttons.items():
            if btn.handle_event(event):
                if action == "audio":
                    if self.sound:
                        muted = self.sound.toggle_mute()
                        btn.text = "AUDIO: OFF" if muted else "AUDIO: ON"
                return action
        return None

    def draw_main_menu(self, surface):
        """Renders animated modern racing main menu."""
        self.anim_tick += 1
        surface.fill(COLOR_BG_DARK)

        # Ambient speed lines / background diagonal grid
        self._draw_ambient_racing_backdrop(surface)

        # Animated Glowing Title: "ULTIMATE SPEED RACING"
        pulse = 0.5 + 0.5 * math.sin(self.anim_tick * 0.05)
        title_font = self.fonts["title_large"]
        title_text = "ULTIMATE SPEED RACING"

        # Shadow & Glow
        glow_color = (int(0 + pulse * 40), int(200 + pulse * 40), 255)
        shadow_surf = title_font.render(title_text, True, (10, 20, 35))
        title_surf = title_font.render(title_text, True, glow_color)

        tx = (SCREEN_WIDTH - title_surf.get_width()) // 2
        ty = 80
        surface.blit(shadow_surf, (tx + 4, ty + 4))
        surface.blit(title_surf, (tx, ty))

        # Subtitle Tagline
        sub_font = self.fonts["subtitle"]
        sub_surf = sub_font.render("HIGH-OCTANE ENDLESS HIGHWAY SIMULATION", True, COLOR_NEON_YELLOW)
        surface.blit(sub_surf, ((SCREEN_WIDTH - sub_surf.get_width()) // 2, ty + 56))

        # Username Input Prompt
        lbl_surf = self.fonts["small_bold"].render("PLAYER USERNAME:", True, COLOR_TEXT_MUTED)
        surface.blit(lbl_surf, ((SCREEN_WIDTH - lbl_surf.get_width()) // 2, 208))
        self.username_input.draw(surface)

        # Selected vehicle pill
        cfg = VEHICLE_CONFIGS[self.selected_vehicle_id]
        v_pill = f"ACTIVE VEHICLE: {cfg['name'].upper()} ({cfg['difficulty'].upper()})"
        v_surf = self.fonts["small_bold"].render(v_pill, True, COLOR_NEON_CYAN)
        surface.blit(v_surf, ((SCREEN_WIDTH - v_surf.get_width()) // 2, 284))

        # Main Buttons
        for btn in self.main_buttons.values():
            btn.draw(surface)

        # Footer copyright & shortcut hint
        hint_surf = self.fonts["small"].render("Controls: Arrows / WASD | Space: Pause | M: Mute Audio", True, COLOR_TEXT_DIM)
        surface.blit(hint_surf, ((SCREEN_WIDTH - hint_surf.get_width()) // 2, SCREEN_HEIGHT - 32))

    # ==========================
    # 2. VEHICLE SELECTION MENU
    # ==========================
    def handle_vehicle_select_events(self, event):
        """Processes vehicle card clicks and confirm/back navigation."""
        for card in self.vehicle_cards:
            if card.handle_event(event):
                self.selected_vehicle_id = card.vehicle_id
                for c in self.vehicle_cards:
                    c.is_selected = (c.vehicle_id == self.selected_vehicle_id)

        for action, btn in self.vehicle_select_buttons.items():
            if btn.handle_event(event):
                return action
        return None

    def draw_vehicle_select(self, surface):
        """Renders vehicle cards showcase screen."""
        self.anim_tick += 1
        surface.fill(COLOR_BG_DARK)
        self._draw_ambient_racing_backdrop(surface)

        # Header Title
        title_surf = self.fonts["title_medium"].render("VEHICLE SELECTION", True, COLOR_NEON_CYAN)
        surface.blit(title_surf, ((SCREEN_WIDTH - title_surf.get_width()) // 2, 40))

        sub_surf = self.fonts["small"].render("CHOOSE YOUR MACHINE • EACH HAS DISTINCT SPEED, ACCELERATION & HANDLING", True, COLOR_TEXT_MUTED)
        surface.blit(sub_surf, ((SCREEN_WIDTH - sub_surf.get_width()) // 2, 85))

        # Vehicle Cards
        for card in self.vehicle_cards:
            card.draw(surface)

        # Bottom Action Buttons
        for btn in self.vehicle_select_buttons.values():
            btn.draw(surface)

    # ==========================
    # 3. HIGH SCORES LEADERBOARD
    # ==========================
    def handle_highscores_events(self, event):
        """Processes back button on leaderboard screen."""
        for action, btn in self.highscore_buttons.items():
            if btn.handle_event(event):
                return action
        return None

    def draw_highscores(self, surface):
        """Renders TOP 5 HIGH SCORES leaderboard table."""
        self.anim_tick += 1
        surface.fill(COLOR_BG_DARK)
        self._draw_ambient_racing_backdrop(surface)

        # Title
        t_surf = self.fonts["title_medium"].render("HALL OF FAME • TOP 5 HIGH SCORES", True, COLOR_TEXT_GOLD)
        surface.blit(t_surf, ((SCREEN_WIDTH - t_surf.get_width()) // 2, 50))

        # Table Container Box
        tbl_w, tbl_h = 820, 420
        tx = (SCREEN_WIDTH - tbl_w) // 2
        ty = 130
        pygame.draw.rect(surface, COLOR_BG_PANEL, (tx, ty, tbl_w, tbl_h), border_radius=12)
        pygame.draw.rect(surface, (55, 65, 85), (tx, ty, tbl_w, tbl_h), width=2, border_radius=12)

        # Table Header
        header_y = ty + 16
        pygame.draw.rect(surface, (18, 22, 34), (tx + 12, header_y, tbl_w - 24, 38), border_radius=6)
        col_x = [tx + 30, tx + 130, tx + 350, tx + 520, tx + 680]
        headers = ["RANK", "RACER", "SCORE", "VEHICLE", "DISTANCE"]
        for cx, h_txt in zip(col_x, headers):
            lbl = self.fonts["small_bold"].render(h_txt, True, COLOR_TEXT_MUTED)
            surface.blit(lbl, (cx, header_y + 10))

        # Top 5 Records
        top_records = self.leaderboard.get_top_scores(limit=5)
        row_y = header_y + 50
        row_h = 56

        rank_badges = ["1ST", "2ND", "3RD", "4TH", "5TH"]
        rank_colors = [COLOR_TEXT_GOLD, (215, 220, 230), (205, 127, 50), COLOR_TEXT_WHITE, COLOR_TEXT_WHITE]

        current_username = self.get_username().strip().lower()

        for idx in range(5):
            curr_y = row_y + idx * row_h
            if idx < len(top_records):
                entry = top_records[idx]
                is_current_player = entry.get("username", "").strip().lower() == current_username

                # Row background (highlight if current player)
                bg_row = (35, 52, 75) if is_current_player else ((28, 34, 48) if idx % 2 == 0 else (24, 28, 40))
                pygame.draw.rect(surface, bg_row, (tx + 12, curr_y, tbl_w - 24, row_h - 6), border_radius=6)

                # Rank
                r_col = rank_colors[idx]
                r_txt = self.fonts["btn"].render(rank_badges[idx], True, r_col)
                surface.blit(r_txt, (col_x[0], curr_y + 12))

                # Username
                u_col = COLOR_NEON_CYAN if is_current_player else COLOR_TEXT_WHITE
                u_txt = self.fonts["btn"].render(entry.get("username", "Unknown")[:14], True, u_col)
                surface.blit(u_txt, (col_x[1], curr_y + 12))

                # Score
                s_txt = self.fonts["btn"].render(f"{entry.get('score', 0):,}", True, COLOR_TEXT_GOLD)
                surface.blit(s_txt, (col_x[2], curr_y + 12))

                # Vehicle
                v_txt = self.fonts["small_bold"].render(entry.get("vehicle", "Car"), True, COLOR_TEXT_MUTED)
                surface.blit(v_txt, (col_x[3], curr_y + 16))

                # Distance
                d_txt = self.fonts["small_bold"].render(entry.get("distance", "--"), True, COLOR_TEXT_WHITE)
                surface.blit(d_txt, (col_x[4], curr_y + 16))
            else:
                # Empty row placeholder
                pygame.draw.rect(surface, (20, 24, 34), (tx + 12, curr_y, tbl_w - 24, row_h - 6), border_radius=6)
                empty_txt = self.fonts["small"].render(f"{rank_badges[idx]}  -- EMPTY RECORD --", True, COLOR_TEXT_DIM)
                surface.blit(empty_txt, (col_x[0], curr_y + 16))

        # Back Button
        for btn in self.highscore_buttons.values():
            btn.draw(surface)

    # ==========================
    # 4. INSTRUCTIONS SCREEN
    # ==========================
    def handle_instructions_events(self, event):
        """Processes back button on instructions screen."""
        for action, btn in self.instructions_buttons.items():
            if btn.handle_event(event):
                return action
        return None

    def draw_instructions(self, surface):
        """Renders controls breakdown and pro driving strategies."""
        self.anim_tick += 1
        surface.fill(COLOR_BG_DARK)
        self._draw_ambient_racing_backdrop(surface)

        # Title
        t_surf = self.fonts["title_medium"].render("HOW TO PLAY & RACING MANUAL", True, COLOR_NEON_ORANGE)
        surface.blit(t_surf, ((SCREEN_WIDTH - t_surf.get_width()) // 2, 50))

        # Controls & Strategy Box
        box_w, box_h = 820, 430
        bx = (SCREEN_WIDTH - box_w) // 2
        by = 120
        pygame.draw.rect(surface, COLOR_BG_PANEL, (bx, by, box_w, box_h), border_radius=12)
        pygame.draw.rect(surface, (55, 65, 85), (bx, by, box_w, box_h), width=2, border_radius=12)

        # Left Column: Controls
        col1_x = bx + 40
        c_title = self.fonts["btn"].render("KEYBOARD CONTROLS", True, COLOR_NEON_CYAN)
        surface.blit(c_title, (col1_x, by + 24))

        controls = [
            ("UP ARROW / W", "Accelerate & Shift Forward"),
            ("DOWN ARROW / S", "Brake Hard & Drift Back"),
            ("LEFT ARROW / A", "Steer Left & Counter-steer"),
            ("RIGHT ARROW / D", "Steer Right & Change Lane"),
            ("SPACEBAR", "Pause / Resume Race"),
            ("ESCAPE", "Exit to Main Menu"),
            ("M KEY", "Toggle Sound & Music Mute")
        ]
        for idx, (key, desc) in enumerate(controls):
            ky = by + 70 + idx * 42
            k_surf = self.fonts["small_bold"].render(key, True, COLOR_NEON_YELLOW)
            d_surf = self.fonts["small"].render(desc, True, COLOR_TEXT_WHITE)
            surface.blit(k_surf, (col1_x, ky))
            surface.blit(d_surf, (col1_x + 160, ky))

        # Vertical Divider
        pygame.draw.line(surface, (45, 55, 75), (bx + 440, by + 24), (bx + 440, by + box_h - 24), 2)

        # Right Column: Strategy & Scoring Rules
        col2_x = bx + 470
        s_title = self.fonts["btn"].render("PRO RACER STRATEGY", True, COLOR_NEON_GREEN)
        surface.blit(s_title, (col2_x, by + 24))

        tips = [
            "• SPEED MULTIPLIER: The faster you drive, the more bonus score you generate each second.",
            "• NEAR MISS BONUSES: Pass closely alongside obstacle cars without crashing for huge points (+250)!",
            "• COMBO CHAINS: Consecutive near misses build your Combo Multiplier up to 5x!",
            "• OFF-ROAD PENALTY: Driving on the dirt shoulder grass decelerates your car.",
            "• POLICE CARS: Highway patrol units travel faster than other traffic - stay vigilant!",
            "• HYPERCARS: Bugatti & Ferrari boast extreme top speeds for mastering high score runs."
        ]
        for idx, tip in enumerate(tips):
            ty = by + 70 + idx * 52
            words = tip.split(" ")
            line1 = " ".join(words[:7])
            line2 = " ".join(words[7:])
            l1_surf = self.fonts["small"].render(line1, True, COLOR_TEXT_WHITE)
            surface.blit(l1_surf, (col2_x, ty))
            if line2:
                l2_surf = self.fonts["small"].render("  " + line2, True, COLOR_TEXT_MUTED)
                surface.blit(l2_surf, (col2_x, ty + 20))

        # Back Button
        for btn in self.instructions_buttons.values():
            btn.draw(surface)

    # ==========================
    # 5. PAUSE MENU OVERLAY
    # ==========================
    def handle_pause_events(self, event):
        """Processes pause overlay buttons."""
        for action, btn in self.pause_buttons.items():
            if btn.handle_event(event):
                if action == "audio":
                    if self.sound:
                        muted = self.sound.toggle_mute()
                        btn.text = "AUDIO: OFF" if muted else "AUDIO: ON"
                return action
        return None

    def draw_pause_overlay(self, surface):
        """Draws frosted glass pause menu."""
        # Dark tint over active race
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 12, 18, 195))
        surface.blit(overlay, (0, 0))

        # Panel Box
        box_w, box_h = 360, 360
        bx = (SCREEN_WIDTH - box_w) // 2
        by = 180
        pygame.draw.rect(surface, COLOR_BG_PANEL, (bx, by, box_w, box_h), border_radius=12)
        pygame.draw.rect(surface, COLOR_NEON_CYAN, (bx, by, box_w, box_h), width=2, border_radius=12)

        # Pause Title
        p_surf = self.fonts["title_medium"].render("RACE PAUSED", True, COLOR_TEXT_WHITE)
        surface.blit(p_surf, ((SCREEN_WIDTH - p_surf.get_width()) // 2, by + 24))

        # Buttons
        for btn in self.pause_buttons.values():
            btn.draw(surface)

    # ==========================
    # 6. GAME OVER SCREEN
    # ==========================
    def handle_game_over_events(self, event):
        """Processes Game Over buttons."""
        for action, btn in self.game_over_buttons.items():
            if btn.handle_event(event):
                return action
        return None

    def draw_game_over(self, surface, stats):
        """
        Renders collision results and records summary.
        stats dict keys: username, vehicle, score, distance, highest_score, is_personal_best, is_new_high
        """
        self.anim_tick += 1
        # Dark semi-transparent tint
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 12, 20, 225))
        surface.blit(overlay, (0, 0))

        # Banner Box
        box_w, box_h = 720, 480
        bx = (SCREEN_WIDTH - box_w) // 2
        by = 80
        pygame.draw.rect(surface, COLOR_BG_PANEL, (bx, by, box_w, box_h), border_radius=14)
        pygame.draw.rect(surface, COLOR_NEON_RED, (bx, by, box_w, box_h), width=3, border_radius=14)

        # GAME OVER Title
        go_surf = self.fonts["title_large"].render("GAME OVER", True, COLOR_NEON_RED)
        surface.blit(go_surf, ((SCREEN_WIDTH - go_surf.get_width()) // 2, by + 24))

        # High score / Personal best badge
        if stats.get("is_new_high"):
            badge_txt = "★ NEW ALL-TIME HIGH SCORE! ★"
            b_col = COLOR_TEXT_GOLD
        elif stats.get("is_personal_best"):
            badge_txt = "★ NEW PERSONAL BEST RECORD! ★"
            b_col = COLOR_NEON_GREEN
        else:
            badge_txt = "RACE COMPLETED"
            b_col = COLOR_TEXT_MUTED

        b_surf = self.fonts["small_bold"].render(badge_txt, True, b_col)
        surface.blit(b_surf, ((SCREEN_WIDTH - b_surf.get_width()) // 2, by + 76))

        # Results Grid Cards
        grid_items = [
            ("PLAYER USERNAME", stats.get("username", "Racer")),
            ("SELECTED VEHICLE", stats.get("vehicle", "Sports Car")),
            ("FINAL SCORE", f"{stats.get('score', 0):,}"),
            ("DISTANCE TRAVELLED", stats.get("distance", "0 m")),
            ("ALL-TIME HIGHEST", f"{stats.get('highest_score', 0):,}")
        ]

        card_y = by + 115
        for idx, (label, val) in enumerate(grid_items):
            iy = card_y + idx * 54
            # Item card background
            pygame.draw.rect(surface, (18, 22, 32), (bx + 40, iy, box_w - 80, 44), border_radius=8)
            lbl = self.fonts["small_bold"].render(label, True, COLOR_TEXT_MUTED)
            surface.blit(lbl, (bx + 60, iy + 14))

            # Value styling
            v_color = COLOR_TEXT_GOLD if "SCORE" in label else COLOR_TEXT_WHITE
            val_surf = self.fonts["btn"].render(str(val), True, v_color)
            surface.blit(val_surf, (bx + box_w - 60 - val_surf.get_width(), iy + 10))

        # Buttons
        for btn in self.game_over_buttons.values():
            btn.draw(surface)

    def _draw_ambient_racing_backdrop(self, surface):
        """Draws subtle neon diagonal racing streaks in the menu background."""
        for i in range(-200, SCREEN_WIDTH + 400, 140):
            offset = (self.anim_tick * 1.5 + i) % (SCREEN_WIDTH + 500) - 250
            start_pos = (offset, -50)
            end_pos = (offset + 300, SCREEN_HEIGHT + 50)
            pygame.draw.line(surface, (20, 26, 40), start_pos, end_pos, 2)
