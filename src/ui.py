"""
ui.py - UI Components: Interactive Buttons, TextInput, Vehicle Cards, and HUD
Provides modern racing-themed interactive widgets with hover transitions,
procedural stat bars, sound triggers, and in-game heads-up display (HUD).
"""

import math
import pygame
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    COLOR_BG_DARK, COLOR_BG_PANEL, COLOR_BG_CARD, COLOR_BG_CARD_HOVER, COLOR_BG_CARD_ACTIVE,
    COLOR_NEON_CYAN, COLOR_NEON_YELLOW, COLOR_NEON_ORANGE, COLOR_NEON_RED, COLOR_NEON_GREEN,
    COLOR_TEXT_WHITE, COLOR_TEXT_MUTED, COLOR_TEXT_DIM, COLOR_TEXT_GOLD
)
from src.vehicles import draw_vehicle_surface


class Button:
    """Modern racing button with hover animation, sound triggers, and click callbacks."""

    def __init__(self, rect, text, font, base_color=COLOR_BG_CARD, hover_color=COLOR_BG_CARD_HOVER,
                 text_color=COLOR_TEXT_WHITE, border_color=COLOR_NEON_CYAN, border_radius=8,
                 callback=None, sound_manager=None):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.base_color = base_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_color = border_color
        self.border_radius = border_radius
        self.callback = callback
        self.sound_manager = sound_manager

        self.is_hovered = False
        self.is_pressed = False
        self.hover_anim = 0.0  # 0.0 to 1.0 interpolation for smooth glow

    def handle_event(self, event):
        """Processes mouse motion and click events."""
        if event.type == pygame.MOUSEMOTION:
            was_hovered = self.is_hovered
            self.is_hovered = self.rect.collidepoint(event.pos)
            if self.is_hovered and not was_hovered and self.sound_manager:
                self.sound_manager.play("click")

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.is_pressed = True
                if self.sound_manager:
                    self.sound_manager.play("select")

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.is_pressed and self.rect.collidepoint(event.pos):
                self.is_pressed = False
                if self.callback:
                    self.callback()
                return True
            self.is_pressed = False
        return False

    def update(self):
        """Smoothly interpolates hover glow."""
        target = 1.0 if self.is_hovered else 0.0
        self.hover_anim += (target - self.hover_anim) * 0.25

    def draw(self, surface):
        """Renders the button with animated neon border and depth."""
        self.update()

        # Interpolate background color
        r = int(self.base_color[0] + (self.hover_color[0] - self.base_color[0]) * self.hover_anim)
        g = int(self.base_color[1] + (self.hover_color[1] - self.base_color[1]) * self.hover_anim)
        b = int(self.base_color[2] + (self.hover_color[2] - self.base_color[2]) * self.hover_anim)
        bg_col = (r, g, b)

        # Draw filled body
        pygame.draw.rect(surface, bg_col, self.rect, border_radius=self.border_radius)

        # Draw border outline with glowing accent on hover
        border_width = 2 if not self.is_hovered else 3
        b_color = self.border_color if self.is_hovered else (50, 60, 80)
        pygame.draw.rect(surface, b_color, self.rect, width=border_width, border_radius=self.border_radius)

        # Render button text
        t_surf = self.font.render(self.text, True, self.text_color if not self.is_hovered else COLOR_TEXT_WHITE)
        t_rect = t_surf.get_rect(center=self.rect.center)
        surface.blit(t_surf, t_rect)


class TextInput:
    """Interactive text entry field for player username."""

    def __init__(self, rect, font, placeholder="ENTER USERNAME...", max_len=14, sound_manager=None):
        self.rect = pygame.Rect(rect)
        self.font = font
        self.placeholder = placeholder
        self.max_len = max_len
        self.sound_manager = sound_manager

        self.text = "Player1"  # Default username
        self.is_focused = False
        self.cursor_counter = 0
        self.cursor_visible = True

    def handle_event(self, event):
        """Handles focus clicks and keystroke inputs."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            was_focused = self.is_focused
            self.is_focused = self.rect.collidepoint(event.pos)
            if self.is_focused and not was_focused and self.sound_manager:
                self.sound_manager.play("click")

        elif event.type == pygame.KEYDOWN and self.is_focused:
            if event.key == pygame.K_BACKSPACE:
                if len(self.text) > 0:
                    self.text = self.text[:-1]
                    if self.sound_manager:
                        self.sound_manager.play("click")
            elif event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                self.is_focused = False
            else:
                # Add valid alphanumeric character or underscore
                if len(self.text) < self.max_len and (event.unicode.isalnum() or event.unicode in "_- "):
                    self.text += event.unicode
                    if self.sound_manager:
                        self.sound_manager.play("click")

    def update(self):
        """Blinks the typing cursor."""
        self.cursor_counter += 1
        if self.cursor_counter >= 30:
            self.cursor_counter = 0
            self.cursor_visible = not self.cursor_visible

    def draw(self, surface):
        """Renders the text input container, label, text, and cursor."""
        self.update()

        # Background container
        bg_col = (20, 24, 36) if not self.is_focused else (28, 34, 52)
        pygame.draw.rect(surface, bg_col, self.rect, border_radius=8)

        # Border outline (Cyan glow when focused)
        border_col = COLOR_NEON_CYAN if self.is_focused else (55, 65, 85)
        border_w = 2 if self.is_focused else 1
        pygame.draw.rect(surface, border_col, self.rect, width=border_w, border_radius=8)

        # Display text or placeholder
        if self.text:
            display_txt = self.text
            txt_surf = self.font.render(display_txt, True, COLOR_TEXT_WHITE)
        else:
            display_txt = self.placeholder
            txt_surf = self.font.render(display_txt, True, COLOR_TEXT_DIM)

        # Position text inside box
        surface.blit(txt_surf, (self.rect.x + 16, self.rect.y + (self.rect.height - txt_surf.get_height()) // 2))

        # Blinking Cursor
        if self.is_focused and self.cursor_visible:
            cur_x = self.rect.x + 16 + (self.font.size(self.text)[0] if self.text else 0) + 2
            cur_y1 = self.rect.y + 10
            cur_y2 = self.rect.y + self.rect.height - 10
            pygame.draw.line(surface, COLOR_NEON_CYAN, (cur_x, cur_y1), (cur_x, cur_y2), 2)


class StatBar:
    """Renders a labeled horizontal meter bar for vehicle specifications."""

    @staticmethod
    def draw(surface, x, y, width, height, label, value, font, fill_color=COLOR_NEON_CYAN):
        """
        value: float 0.0 to 1.0
        """
        # Label
        lbl_surf = font.render(label, True, COLOR_TEXT_MUTED)
        surface.blit(lbl_surf, (x, y))

        bar_x = x + 105
        bar_w = width - 105
        bar_y = y + 2
        bar_h = height - 4

        # Background track
        pygame.draw.rect(surface, (20, 24, 34), (bar_x, bar_y, bar_w, bar_h), border_radius=3)

        # Filled meter
        fill_w = int(bar_w * max(0.0, min(1.0, value)))
        if fill_w > 0:
            pygame.draw.rect(surface, fill_color, (bar_x, bar_y, fill_w, bar_h), border_radius=3)

        # Subtle outline
        pygame.draw.rect(surface, (45, 55, 75), (bar_x, bar_y, bar_w, bar_h), width=1, border_radius=3)


class VehicleCard:
    """Card widget for selecting and viewing vehicle statistics."""

    def __init__(self, rect, vehicle_config, fonts, sound_manager=None):
        self.rect = pygame.Rect(rect)
        self.config = vehicle_config
        self.fonts = fonts
        self.sound_manager = sound_manager
        self.vehicle_id = vehicle_config["id"]
        self.is_selected = False
        self.is_hovered = False

        # Pre-render vehicle preview sprite
        self.preview_sprite = draw_vehicle_surface(
            self.vehicle_id,
            self.config["width"],
            self.config["height"],
            is_braking=False
        )

    def handle_event(self, event):
        """Checks mouse hover and selection clicks."""
        if event.type == pygame.MOUSEMOTION:
            was_hovered = self.is_hovered
            self.is_hovered = self.rect.collidepoint(event.pos)
            if self.is_hovered and not was_hovered and self.sound_manager:
                self.sound_manager.play("click")

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.sound_manager:
                    self.sound_manager.play("select")
                return True
        return False

    def draw(self, surface):
        """Renders the vehicle card, preview, stats, and difficulty rating."""
        # Background card
        if self.is_selected:
            bg_col = (25, 45, 70)
            border_col = COLOR_NEON_CYAN
            border_w = 3
        elif self.is_hovered:
            bg_col = COLOR_BG_CARD_HOVER
            border_col = COLOR_NEON_YELLOW
            border_w = 2
        else:
            bg_col = COLOR_BG_CARD
            border_col = (45, 55, 75)
            border_w = 1

        pygame.draw.rect(surface, bg_col, self.rect, border_radius=12)
        pygame.draw.rect(surface, border_col, self.rect, width=border_w, border_radius=12)

        # Vehicle Title
        title_font = self.fonts["card_title"]
        name_surf = title_font.render(self.config["name"], True, COLOR_TEXT_WHITE)
        surface.blit(name_surf, (self.rect.x + (self.rect.width - name_surf.get_width()) // 2, self.rect.y + 12))

        # Vehicle Category Subtitle
        cat_font = self.fonts["small"]
        cat_surf = cat_font.render(self.config["category"], True, COLOR_TEXT_MUTED)
        surface.blit(cat_surf, (self.rect.x + (self.rect.width - cat_surf.get_width()) // 2, self.rect.y + 34))

        # Vehicle Graphic Preview Box
        preview_box_h = 120
        box_y = self.rect.y + 54
        pygame.draw.rect(
            surface, (15, 18, 26),
            (self.rect.x + 14, box_y, self.rect.width - 28, preview_box_h),
            border_radius=8
        )
        # Center vehicle sprite in box
        spr_rect = self.preview_sprite.get_rect(center=(self.rect.centerx, box_y + preview_box_h // 2))
        surface.blit(self.preview_sprite, spr_rect)

        # Difficulty Badge
        diff_str = f"Difficulty: {self.config['difficulty']}"
        diff_color = {
            "Easy": COLOR_NEON_GREEN,
            "Medium": COLOR_NEON_YELLOW,
            "Hard": COLOR_NEON_ORANGE,
            "Expert": COLOR_NEON_RED
        }.get(self.config["difficulty"], COLOR_TEXT_WHITE)

        diff_surf = self.fonts["small_bold"].render(diff_str, True, diff_color)
        surface.blit(diff_surf, (self.rect.x + (self.rect.width - diff_surf.get_width()) // 2, self.rect.y + 184))

        # Vehicle Stat Bars
        stat_y = self.rect.y + 210
        stat_bar_w = self.rect.width - 32
        bars = self.config["stat_bars"]

        colors = [COLOR_NEON_CYAN, COLOR_NEON_GREEN, COLOR_NEON_YELLOW, COLOR_NEON_ORANGE]
        for idx, (label, val) in enumerate(bars.items()):
            StatBar.draw(
                surface, self.rect.x + 16, stat_y + idx * 24,
                stat_bar_w, 18, label, val, self.fonts["small"], fill_color=colors[idx % len(colors)]
            )

        # Selected Indicator Badge
        if self.is_selected:
            sel_rect = pygame.Rect(self.rect.x + 20, self.rect.y + self.rect.height - 38, self.rect.width - 40, 26)
            pygame.draw.rect(surface, COLOR_NEON_CYAN, sel_rect, border_radius=6)
            sel_txt = self.fonts["small_bold"].render("SELECTED", True, (10, 15, 25))
            surface.blit(sel_txt, sel_txt.get_rect(center=sel_rect.center))


class HUD:
    """Heads-Up Display during active racing: Speedometer, Score, Distance, Popups."""

    def __init__(self, fonts):
        self.fonts = fonts

    def draw(self, surface, player, score_manager, traffic_manager, sound_manager):
        """Renders complete HUD elements."""
        # 1. Top HUD Glass Bar
        bar_h = 60
        hud_surf = pygame.Surface((SCREEN_WIDTH, bar_h), pygame.SRCALPHA)
        hud_surf.fill((12, 16, 24, 215))
        pygame.draw.line(hud_surf, (45, 55, 75), (0, bar_h - 1), (SCREEN_WIDTH, bar_h - 1), 2)
        surface.blit(hud_surf, (0, 0))

        # Score Display (Top Left)
        score_val = score_manager.get_display_score()
        score_lbl = self.fonts["small"].render("SCORE", True, COLOR_TEXT_MUTED)
        score_num = self.fonts["hud_val"].render(f"{score_val:,}", True, COLOR_TEXT_GOLD)
        surface.blit(score_lbl, (24, 8))
        surface.blit(score_num, (24, 24))

        # Distance Display (Center Left)
        dist_str = score_manager.get_display_distance()
        dist_lbl = self.fonts["small"].render("DISTANCE", True, COLOR_TEXT_MUTED)
        dist_num = self.fonts["hud_val"].render(dist_str, True, COLOR_TEXT_WHITE)
        surface.blit(dist_lbl, (230, 8))
        surface.blit(dist_num, (230, 24))

        # Active Vehicle Badge (Center Right)
        veh_lbl = self.fonts["small"].render("VEHICLE", True, COLOR_TEXT_MUTED)
        veh_name = self.fonts["small_bold"].render(player.name, True, COLOR_NEON_CYAN)
        surface.blit(veh_lbl, (SCREEN_WIDTH - 380, 8))
        surface.blit(veh_name, (SCREEN_WIDTH - 380, 28))

        # Audio Status Indicator (Top Right)
        mute_str = "[M] SOUND: OFF" if (sound_manager and sound_manager.muted) else "[M] SOUND: ON"
        mute_col = COLOR_NEON_RED if (sound_manager and sound_manager.muted) else COLOR_NEON_GREEN
        mute_surf = self.fonts["small_bold"].render(mute_str, True, mute_col)
        surface.blit(mute_surf, (SCREEN_WIDTH - 150, 20))

        # 2. Modern Speedometer Gauge (Bottom Right)
        kmh = score_manager.get_virtual_speed_kmh(player.speed)
        gauge_w, gauge_h = 190, 86
        gx = SCREEN_WIDTH - gauge_w - 20
        gy = SCREEN_HEIGHT - gauge_h - 20

        gauge_bg = pygame.Surface((gauge_w, gauge_h), pygame.SRCALPHA)
        gauge_bg.fill((14, 18, 28, 220))
        pygame.draw.rect(gauge_bg, (40, 50, 70), (0, 0, gauge_w, gauge_h), width=2, border_radius=10)
        surface.blit(gauge_bg, (gx, gy))

        # Speed Value & Unit
        kmh_txt = self.fonts["speed_gauge"].render(f"{kmh}", True, COLOR_NEON_CYAN)
        surface.blit(kmh_txt, (gx + 16, gy + 12))
        unit_txt = self.fonts["small_bold"].render("KM / H", True, COLOR_TEXT_MUTED)
        surface.blit(unit_txt, (gx + kmh_txt.get_width() + 22, gy + 32))

        # Tachometer Dynamic Progress Bar
        speed_ratio = (player.speed - 7.0) / (player.max_speed - 7.0)
        tacho_w = gauge_w - 32
        tacho_h = 8
        pygame.draw.rect(surface, (25, 30, 42), (gx + 16, gy + 62, tacho_w, tacho_h), border_radius=3)
        fill_tacho = int(tacho_w * max(0.0, min(1.0, speed_ratio)))
        bar_col = COLOR_NEON_GREEN if speed_ratio < 0.7 else (COLOR_NEON_ORANGE if speed_ratio < 0.9 else COLOR_NEON_RED)
        if fill_tacho > 0:
            pygame.draw.rect(surface, bar_col, (gx + 16, gy + 62, fill_tacho, tacho_h), border_radius=3)

        # 3. Active Near-Miss Combo Counter (Bottom Left)
        if score_manager.combo > 1:
            combo_surf = self.fonts["title_medium"].render(f"{score_manager.combo}x COMBO!", True, COLOR_NEON_ORANGE)
            surface.blit(combo_surf, (24, SCREEN_HEIGHT - 60))

        # 4. Floating Animated Near-Miss Notifications
        for notif in score_manager.notifications:
            notif_surf = self.fonts["small_bold"].render(notif.text, True, notif.color)
            # Create alpha surface
            alpha_surf = pygame.Surface(notif_surf.get_size(), pygame.SRCALPHA)
            alpha_surf.blit(notif_surf, (0, 0))
            alpha_surf.set_alpha(notif.alpha)
            surface.blit(alpha_surf, (int(notif.x - notif_surf.get_width() // 2), int(notif.y)))
