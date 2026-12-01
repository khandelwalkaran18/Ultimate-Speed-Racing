"""
road.py - Road Geometry, Lane Markings, and Roadside Scenery Manager
Renders the endless highway, animated scrolling lane dashes, red/white curbs,
steel guardrails, and roadside environment items (trees, street lamps, highway signs).
"""

import math
import random
import pygame
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, ROAD_WIDTH, ROAD_LEFT, ROAD_RIGHT,
    ROAD_CENTER_X, NUM_LANES, LANE_WIDTH, LANE_CENTERS,
    COLOR_ASPHALT, COLOR_ROAD_MARKING, COLOR_ROAD_DIVIDER,
    COLOR_CURB_RED, COLOR_CURB_WHITE, COLOR_GRASS_DARK, COLOR_GRASS_LIGHT,
    COLOR_GUARD_RAIL, COLOR_DIRT_SHOULDER
)


class RoadsideObject:
    """Represents a procedural scenery object placed on the roadside grass."""

    def __init__(self, side, y_pos, obj_type=None):
        self.side = side  # "left" or "right"
        self.y = y_pos
        self.obj_type = obj_type or random.choice(["tree", "tree", "lamp", "rock", "sign"])

        # Determine horizontal position based on side
        if self.side == "left":
            self.x = random.randint(40, ROAD_LEFT - 50)
        else:
            self.x = random.randint(ROAD_RIGHT + 35, SCREEN_WIDTH - 60)

        # Unique styling parameters
        self.tree_radius = random.randint(18, 30)
        self.tree_shade = random.choice([
            (24, 115, 48), (32, 138, 58), (20, 95, 40), (16, 82, 34)
        ])
        self.sign_text = random.choice(["SPEED", "100 km/h", "SURVIVE", "CAUTION", "RADAR"])

    def update(self, speed):
        """Scrolls the object downwards."""
        self.y += speed

    def draw(self, surface, font):
        """Renders the scenery object."""
        if self.obj_type == "tree":
            # Trunk
            pygame.draw.rect(surface, (75, 48, 28), (self.x - 4, self.y + 6, 8, 14), border_radius=2)
            # Tree Foliage (layered circles for 3D depth)
            pygame.draw.circle(surface, (12, 55, 24, 120), (self.x + 3, self.y + 3), self.tree_radius)
            pygame.draw.circle(surface, self.tree_shade, (self.x, self.y), self.tree_radius)
            highlight_color = (min(255, self.tree_shade[0] + 25), min(255, self.tree_shade[1] + 30), min(255, self.tree_shade[2] + 20))
            pygame.draw.circle(surface, highlight_color, (self.x - 4, self.y - 4), self.tree_radius - 6)

        elif self.obj_type == "lamp":
            # Street Lamp Post
            pygame.draw.circle(surface, (50, 55, 65), (self.x, self.y), 5)
            arm_dir = 1 if self.side == "left" else -1
            pygame.draw.line(surface, (140, 145, 155), (self.x, self.y), (self.x + 18 * arm_dir, self.y), 3)
            # Glowing light fixture
            lamp_color = (255, 245, 160)
            pygame.draw.circle(surface, lamp_color, (self.x + 18 * arm_dir, self.y), 5)

        elif self.obj_type == "sign":
            # Roadside Highway Signboard
            w, h = 48, 24
            pygame.draw.rect(surface, (50, 60, 70), (self.x + w // 2 - 2, self.y, 4, 30))
            pygame.draw.rect(surface, (20, 100, 50), (self.x, self.y - h, w, h), border_radius=4)
            pygame.draw.rect(surface, (250, 250, 250), (self.x, self.y - h, w, h), width=2, border_radius=4)
            if font:
                txt = font.render(self.sign_text, True, (255, 255, 255))
                surface.blit(txt, (self.x + (w - txt.get_width()) // 2, self.y - h + (h - txt.get_height()) // 2))

        elif self.obj_type == "rock":
            # Gray rock cluster
            pygame.draw.ellipse(surface, (90, 95, 105), (self.x - 12, self.y - 8, 24, 16))
            pygame.draw.ellipse(surface, (130, 135, 145), (self.x - 8, self.y - 6, 14, 10))


class Road:
    """Manages road scrolling, lane markings, curbs, guard rails, and roadside scenery."""

    def __init__(self):
        self.scroll_y = 0.0
        self.curb_height = 40
        self.dash_length = 45
        self.dash_gap = 35
        self.total_dash_cycle = self.dash_length + self.dash_gap

        # Skid marks list left on the road
        # Each item: [surf, (x, y), alpha]
        self.skid_marks = []

        # Font for roadside signs
        try:
            self.sign_font = pygame.font.SysFont("arial", 9, bold=True)
        except Exception:
            self.sign_font = None

        # Roadside scenery objects
        self.scenery_objects = []
        self._init_scenery()

    def _init_scenery(self):
        """Populates initial roadside scenery items."""
        for y in range(-100, SCREEN_HEIGHT + 100, 90):
            # Left side
            self.scenery_objects.append(RoadsideObject("left", y))
            # Right side
            self.scenery_objects.append(RoadsideObject("right", y + random.randint(-30, 30)))

    def add_skid_mark(self, x, y, width=6, height=12):
        """Leaves a dark rubber tire skid mark on the asphalt."""
        if len(self.skid_marks) > 120:
            self.skid_marks.pop(0)
        self.skid_marks.append({
            "rect": pygame.Rect(x - width // 2, y, width, height),
            "alpha": 180
        })

    def update(self, speed):
        """Updates road scroll offset and scenery positions."""
        self.scroll_y = (self.scroll_y + speed) % self.total_dash_cycle

        # Update skid marks scrolling down
        for mark in self.skid_marks:
            mark["rect"].y += int(speed)
            mark["alpha"] = max(0, mark["alpha"] - 0.4)
        # Prune invisible or off-screen skid marks
        self.skid_marks = [m for m in self.skid_marks if m["rect"].y < SCREEN_HEIGHT + 20 and m["alpha"] > 5]

        # Update roadside scenery
        for obj in self.scenery_objects:
            obj.update(speed)

        # Remove objects that scrolled past bottom and recycle at top
        for obj in self.scenery_objects:
            if obj.y > SCREEN_HEIGHT + 60:
                obj.y = random.randint(-120, -40)
                obj.obj_type = random.choice(["tree", "tree", "lamp", "rock", "sign"])
                if obj.side == "left":
                    obj.x = random.randint(40, ROAD_LEFT - 50)
                else:
                    obj.x = random.randint(ROAD_RIGHT + 35, SCREEN_WIDTH - 60)

    def draw(self, surface):
        """Draws the complete road, lanes, curbs, guardrails, and environment."""
        # 1. Background Grass (Scrolling gradient strips)
        surface.fill(COLOR_GRASS_DARK)

        # Subtly alternating grass terrain bands
        band_h = 80
        grass_offset = int(self.scroll_y * 1.5) % band_h
        for gy in range(-band_h, SCREEN_HEIGHT + band_h, band_h):
            pygame.draw.rect(surface, COLOR_GRASS_LIGHT, (0, gy + grass_offset, ROAD_LEFT, band_h // 2))
            pygame.draw.rect(surface, COLOR_GRASS_LIGHT, (ROAD_RIGHT, gy + grass_offset, SCREEN_WIDTH - ROAD_RIGHT, band_h // 2))

        # 2. Dirt Shoulders right next to curbs
        shoulder_w = 16
        pygame.draw.rect(surface, COLOR_DIRT_SHOULDER, (ROAD_LEFT - shoulder_w, 0, shoulder_w, SCREEN_HEIGHT))
        pygame.draw.rect(surface, COLOR_DIRT_SHOULDER, (ROAD_RIGHT, 0, shoulder_w, SCREEN_HEIGHT))

        # 3. Main Asphalt Highway Surface
        pygame.draw.rect(surface, COLOR_ASPHALT, (ROAD_LEFT, 0, ROAD_WIDTH, SCREEN_HEIGHT))

        # Subtle road asphalt edge borders
        pygame.draw.line(surface, (60, 64, 75), (ROAD_LEFT, 0), (ROAD_LEFT, SCREEN_HEIGHT), 2)
        pygame.draw.line(surface, (60, 64, 75), (ROAD_RIGHT, 0), (ROAD_RIGHT, SCREEN_HEIGHT), 2)

        # 4. Skid Marks on the road
        for mark in self.skid_marks:
            skid_surf = pygame.Surface((mark["rect"].width, mark["rect"].height), pygame.SRCALPHA)
            skid_surf.fill((20, 22, 26, int(mark["alpha"])))
            surface.blit(skid_surf, (mark["rect"].x, mark["rect"].y))

        # 5. Lane Dividers
        # White dashed lines separating Lane 0-1 and Lane 2-3
        # Center double yellow divider separating Lane 1-2
        cycle = self.total_dash_cycle
        offset = int(self.scroll_y) % cycle

        for i in range(1, NUM_LANES):
            lane_x = ROAD_LEFT + i * LANE_WIDTH
            is_center_divider = (i == NUM_LANES // 2)

            for dy in range(-cycle, SCREEN_HEIGHT + cycle, cycle):
                mark_y = dy + offset

                if is_center_divider:
                    # Double Solid/Dashed Yellow divider in the middle
                    pygame.draw.rect(surface, COLOR_ROAD_DIVIDER, (lane_x - 4, mark_y, 3, self.dash_length))
                    pygame.draw.rect(surface, COLOR_ROAD_DIVIDER, (lane_x + 1, mark_y, 3, self.dash_length))
                else:
                    # White dashed lane marker
                    pygame.draw.rect(surface, COLOR_ROAD_MARKING, (lane_x - 2, mark_y, 4, self.dash_length))

        # 6. Red & White Curbs (Alternating scrolling blocks)
        curb_w = 10
        curb_cycle = self.curb_height * 2
        curb_offset = int(self.scroll_y * 1.2) % curb_cycle

        for cy in range(-curb_cycle, SCREEN_HEIGHT + curb_cycle, curb_cycle):
            y_pos = cy + curb_offset
            # Red segment
            pygame.draw.rect(surface, COLOR_CURB_RED, (ROAD_LEFT - curb_w, y_pos, curb_w, self.curb_height))
            pygame.draw.rect(surface, COLOR_CURB_RED, (ROAD_RIGHT, y_pos, curb_w, self.curb_height))
            # White segment
            pygame.draw.rect(surface, COLOR_CURB_WHITE, (ROAD_LEFT - curb_w, y_pos + self.curb_height, curb_w, self.curb_height))
            pygame.draw.rect(surface, COLOR_CURB_WHITE, (ROAD_RIGHT, y_pos + self.curb_height, curb_w, self.curb_height))

        # 7. Steel Guardrails
        rail_offset = 24
        rail_left_x = ROAD_LEFT - rail_offset
        rail_right_x = ROAD_RIGHT + rail_offset

        pygame.draw.line(surface, COLOR_GUARD_RAIL, (rail_left_x, 0), (rail_left_x, SCREEN_HEIGHT), 4)
        pygame.draw.line(surface, COLOR_GUARD_RAIL, (rail_right_x, 0), (rail_right_x, SCREEN_HEIGHT), 4)

        # Guardrail posts
        post_gap = 50
        post_offset = int(self.scroll_y) % post_gap
        for py in range(-post_gap, SCREEN_HEIGHT + post_gap, post_gap):
            post_y = py + post_offset
            pygame.draw.rect(surface, (120, 125, 135), (rail_left_x - 3, post_y, 6, 8))
            pygame.draw.rect(surface, (120, 125, 135), (rail_right_x - 3, post_y, 6, 8))

        # 8. Roadside Scenery (Trees, lamps, signs)
        for obj in self.scenery_objects:
            obj.draw(surface, self.sign_font)
