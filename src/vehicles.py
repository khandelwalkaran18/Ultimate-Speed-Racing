"""
vehicles.py - Vehicle Models, Specifications, and Procedural Graphic Renderers
Provides stat presets, difficulty ratings, and customized procedural top-down
drawing routines for all 5 player vehicles and diverse traffic obstacle vehicles.
"""

import math
import pygame


# Vehicle Specifications Dictionary
VEHICLE_CONFIGS = {
    "sports_car": {
        "id": "sports_car",
        "name": "Normal Sports Car",
        "category": "Street Class",
        "description": "Balanced street racer with steady handling and dependable brakes.",
        "difficulty": "Easy",
        "difficulty_rating": 1,
        "width": 46,
        "height": 84,
        "max_speed": 24.0,       # ~200 km/h
        "acceleration": 0.18,
        "handling": 5.4,
        "braking": 0.36,
        "primary_color": (20, 110, 240),      # Electric Cobalt Blue
        "secondary_color": (240, 245, 255),  # Pure White stripes
        "accent_color": (0, 220, 255),
        "stat_bars": {
            "Speed": 0.65,
            "Acceleration": 0.60,
            "Handling": 0.70,
            "Braking": 0.70,
        }
    },
    "truck": {
        "id": "truck",
        "name": "Heavy Hauler Truck",
        "category": "Heavy Commercial",
        "description": "Massive 18-wheeler cab with high momentum and wide lane presence.",
        "difficulty": "Medium",
        "difficulty_rating": 3,
        "width": 58,
        "height": 115,
        "max_speed": 18.5,       # ~150 km/h
        "acceleration": 0.11,
        "handling": 3.8,
        "braking": 0.22,
        "primary_color": (210, 50, 40),       # Industrial Fire Red
        "secondary_color": (180, 185, 195),  # Chrome / Silver
        "accent_color": (255, 160, 20),      # Amber clearance
        "stat_bars": {
            "Speed": 0.45,
            "Acceleration": 0.35,
            "Handling": 0.40,
            "Braking": 0.40,
        }
    },
    "bike": {
        "id": "bike",
        "name": "Lightning Superbike",
        "category": "Racing Two-Wheeler",
        "description": "Ultra-narrow racing bike with lightning acceleration and extreme agility.",
        "difficulty": "Hard",
        "difficulty_rating": 4,
        "width": 26,
        "height": 62,
        "max_speed": 28.0,       # ~250 km/h
        "acceleration": 0.32,
        "handling": 7.6,
        "braking": 0.50,
        "primary_color": (46, 213, 115),      # Cyber Lime Green
        "secondary_color": (30, 35, 45),     # Carbon Matte Black
        "accent_color": (255, 230, 40),
        "stat_bars": {
            "Speed": 0.80,
            "Acceleration": 0.95,
            "Handling": 0.95,
            "Braking": 0.85,
        }
    },
    "bugatti": {
        "id": "bugatti",
        "name": "Bugatti Hypercar",
        "category": "Hypercar Elite",
        "description": "Legendary quad-turbo hypercar with blistering terminal highway speed.",
        "difficulty": "Expert",
        "difficulty_rating": 5,
        "width": 52,
        "height": 92,
        "max_speed": 35.0,       # ~340 km/h - Highest speed in game
        "acceleration": 0.28,
        "handling": 6.2,
        "braking": 0.42,
        "primary_color": (10, 80, 220),       # French Racing Blue
        "secondary_color": (20, 24, 32),     # Deep Carbon Black
        "accent_color": (0, 230, 255),       # Neon Cyan LED
        "stat_bars": {
            "Speed": 1.00,
            "Acceleration": 0.85,
            "Handling": 0.78,
            "Braking": 0.80,
        }
    },
    "ferrari": {
        "id": "ferrari",
        "name": "Ferrari Scuderia",
        "category": "Supercar Exotic",
        "description": "Purebred Italian exotic with explosive acceleration and razor cornering.",
        "difficulty": "Expert",
        "difficulty_rating": 5,
        "width": 50,
        "height": 88,
        "max_speed": 32.5,       # ~315 km/h - Super high speed
        "acceleration": 0.30,
        "handling": 6.8,
        "braking": 0.46,
        "primary_color": (230, 25, 35),       # Rosso Corsa Red
        "secondary_color": (25, 25, 30),     # Carbon Aero Trim
        "accent_color": (255, 215, 0),       # Modena Yellow Shield
        "stat_bars": {
            "Speed": 0.92,
            "Acceleration": 0.92,
            "Handling": 0.88,
            "Braking": 0.90,
        }
    }
}


def draw_vehicle_surface(vehicle_id, width, height, is_braking=False, tilt_angle=0.0):
    """
    Renders an original, high-definition procedural vehicle sprite.
    Returns a pygame.Surface with per-pixel alpha transparency.
    """
    surface = pygame.Surface((width + 16, height + 16), pygame.SRCALPHA)
    cx = (width + 16) // 2
    cy = (height + 16) // 2
    w = width
    h = height

    # 1. Soft Drop Shadow (Gives realistic depth over asphalt)
    shadow_rect = pygame.Rect(cx - w // 2 + 2, cy - h // 2 + 5, w, h)
    shadow_surf = pygame.Surface((w + 8, h + 8), pygame.SRCALPHA)
    pygame.draw.rect(shadow_surf, (10, 12, 18, 90), (4, 4, w, h), border_radius=max(4, w // 6))
    surface.blit(shadow_surf, (shadow_rect.x - 4, shadow_rect.y - 4))

    # Center origin coordinates for vehicle body
    bx = cx - w // 2
    by = cy - h // 2

    # Draw specific vehicle model
    if vehicle_id == "sports_car":
        _draw_sports_car(surface, bx, by, w, h, is_braking)
    elif vehicle_id == "truck":
        _draw_truck(surface, bx, by, w, h, is_braking)
    elif vehicle_id == "bike":
        _draw_bike(surface, bx, by, w, h, is_braking)
    elif vehicle_id == "bugatti":
        _draw_bugatti(surface, bx, by, w, h, is_braking)
    elif vehicle_id == "ferrari":
        _draw_ferrari(surface, bx, by, w, h, is_braking)
    else:
        # Generic fallback
        _draw_sports_car(surface, bx, by, w, h, is_braking)

    # Apply lateral steering tilt if provided
    if abs(tilt_angle) > 0.05:
        surface = pygame.transform.rotate(surface, tilt_angle)

    return surface


def _draw_sports_car(surface, x, y, w, h, is_braking):
    """Procedurally draws the Normal Sports Car (Cobalt Blue with Racing Stripes)."""
    # Wheels
    wheel_w, wheel_h = 7, 16
    for wx, wy in [(x - 2, y + 14), (x + w - 5, y + 14), (x - 2, y + h - 26), (x + w - 5, y + h - 26)]:
        pygame.draw.rect(surface, (20, 22, 26), (wx, wy, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(surface, (120, 130, 140), (wx + 2, wy + 4, 3, 8))

    # Main Body Shell
    body_color = (25, 115, 235)
    body_rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, body_color, body_rect, border_radius=10)

    # Racing Stripes (Dual White)
    stripe_w = 4
    stripe_color = (245, 245, 250)
    pygame.draw.rect(surface, stripe_color, (x + w // 2 - 5, y + 2, stripe_w, h - 4))
    pygame.draw.rect(surface, stripe_color, (x + w // 2 + 1, y + 2, stripe_w, h - 4))

    # Windshield and Cabin Glass (Tinted cyan-gray)
    glass_color = (40, 55, 75)
    glass_highlight = (80, 110, 145)
    # Front windshield
    pygame.draw.polygon(surface, glass_color, [
        (x + 7, y + 36), (x + w - 7, y + 36),
        (x + w - 9, y + 22), (x + 9, y + 22)
    ])
    pygame.draw.polygon(surface, glass_highlight, [
        (x + 11, y + 33), (x + 16, y + 33),
        (x + 18, y + 24), (x + 13, y + 24)
    ])
    # Roof
    pygame.draw.rect(surface, body_color, (x + 8, y + 36, w - 16, 22))
    # Rear window
    pygame.draw.polygon(surface, glass_color, [
        (x + 8, y + 58), (x + w - 8, y + 58),
        (x + w - 10, y + 68), (x + 10, y + 68)
    ])

    # Rear Wing / Spoiler
    spoiler_color = (15, 70, 160)
    pygame.draw.rect(surface, spoiler_color, (x + 3, y + h - 8, w - 6, 6), border_radius=2)

    # Headlights (Front Glowing Yellow/White)
    pygame.draw.rect(surface, (255, 250, 180), (x + 4, y + 2, 8, 4), border_radius=2)
    pygame.draw.rect(surface, (255, 250, 180), (x + w - 12, y + 2, 8, 4), border_radius=2)

    # Taillights (Red / Glowing Hot Red on braking)
    tail_color = (255, 40, 50) if is_braking else (180, 20, 30)
    tail_h = 5 if is_braking else 3
    pygame.draw.rect(surface, tail_color, (x + 4, y + h - 3, 9, tail_h), border_radius=2)
    pygame.draw.rect(surface, tail_color, (x + w - 13, y + h - 3, 9, tail_h), border_radius=2)


def _draw_truck(surface, x, y, w, h, is_braking):
    """Procedurally draws the Heavy Hauler Truck (Industrial Red Cab with Chrome Trim)."""
    # 6 Heavy Wheels
    wheel_w, wheel_h = 8, 18
    wheel_pos = [
        (x - 3, y + 16), (x + w - 5, y + 16),
        (x - 3, y + 62), (x + w - 5, y + 62),
        (x - 3, y + 86), (x + w - 5, y + 86)
    ]
    for wx, wy in wheel_pos:
        pygame.draw.rect(surface, (22, 24, 28), (wx, wy, wheel_w, wheel_h), border_radius=3)
        pygame.draw.rect(surface, (140, 145, 155), (wx + 2, wy + 4, 4, 10))

    # Main Cab Body
    cab_color = (215, 45, 35)
    cab_rect = pygame.Rect(x, y + 4, w, 52)
    pygame.draw.rect(surface, cab_color, cab_rect, border_radius=6)

    # Rear Chassis Bed
    bed_color = (55, 60, 72)
    pygame.draw.rect(surface, bed_color, (x + 4, y + 56, w - 8, h - 60), border_radius=4)
    # Fifth-wheel hitch coupling
    pygame.draw.circle(surface, (180, 185, 195), (x + w // 2, y + 80), 9)
    pygame.draw.circle(surface, (30, 32, 40), (x + w // 2, y + 80), 4)

    # Chrome Exhaust Smokestacks (Left & Right)
    pygame.draw.rect(surface, (200, 205, 215), (x + 1, y + 42, 4, 16), border_radius=2)
    pygame.draw.rect(surface, (200, 205, 215), (x + w - 5, y + 42, 4, 16), border_radius=2)

    # Large Truck Windshield
    glass_color = (35, 50, 70)
    pygame.draw.rect(surface, glass_color, (x + 6, y + 14, w - 12, 14), border_radius=3)
    pygame.draw.line(surface, (200, 205, 215), (x + w // 2, y + 14), (x + w // 2, y + 28), 2)

    # Front Chrome Grille and Bumper
    pygame.draw.rect(surface, (220, 225, 235), (x + 8, y + 2, w - 16, 5), border_radius=2)
    for gx in range(x + 12, x + w - 12, 5):
        pygame.draw.line(surface, (40, 42, 48), (gx, y + 2), (gx, y + 7), 1)

    # Amber Roof Clearance Lights
    for ax in [x + 8, x + w // 2 - 4, x + w - 12]:
        pygame.draw.rect(surface, (255, 180, 30), (ax, y + 10, 4, 3), border_radius=1)

    # Taillights (Heavy Double Bars)
    tail_color = (255, 40, 50) if is_braking else (180, 25, 30)
    pygame.draw.rect(surface, tail_color, (x + 6, y + h - 5, 12, 4), border_radius=1)
    pygame.draw.rect(surface, tail_color, (x + w - 18, y + h - 5, 12, 4), border_radius=1)


def _draw_bike(surface, x, y, w, h, is_braking):
    """Procedurally draws the Lightning Superbike (Cyber Lime Green with Rider Helmet)."""
    cx = x + w // 2

    # Wheels (Front & Rear narrow racing slicks)
    # Front wheel
    pygame.draw.rect(surface, (22, 24, 28), (cx - 4, y + 2, 8, 16), border_radius=3)
    # Rear wheel
    pygame.draw.rect(surface, (22, 24, 28), (cx - 5, y + h - 18, 10, 18), border_radius=3)

    # Main Frame & Fuel Tank (Fluorescent Lime Green)
    tank_color = (46, 213, 115)
    pygame.draw.polygon(surface, tank_color, [
        (cx - 7, y + 16), (cx + 7, y + 16),
        (cx + 9, y + 36), (cx - 9, y + 36)
    ])

    # Handlebars
    pygame.draw.line(surface, (140, 145, 155), (cx - 12, y + 18), (cx + 12, y + 18), 3)
    pygame.draw.circle(surface, (30, 30, 30), (cx - 12, y + 18), 3)
    pygame.draw.circle(surface, (30, 30, 30), (cx + 12, y + 18), 3)

    # Rider Helmet (Black aerodynamic helmet with tinted gold visor)
    pygame.draw.ellipse(surface, (25, 30, 36), (cx - 7, y + 24, 14, 18))
    # Visor
    pygame.draw.arc(surface, (255, 215, 0), (cx - 6, y + 23, 12, 10), 0.2, math.pi - 0.2, 3)

    # Rider Leathers / Shoulders
    pygame.draw.polygon(surface, (38, 44, 54), [
        (cx - 11, y + 38), (cx + 11, y + 38),
        (cx + 8, y + 50), (cx - 8, y + 50)
    ])
    # Green accent stripe across leathers
    pygame.draw.line(surface, tank_color, (cx - 8, y + 42), (cx + 8, y + 42), 2)

    # Dual Under-seat Exhausts
    pygame.draw.rect(surface, (180, 185, 190), (cx - 6, y + h - 8, 3, 6))
    pygame.draw.rect(surface, (180, 185, 190), (cx + 3, y + h - 8, 3, 6))

    # Bright Center LED Headlight
    pygame.draw.circle(surface, (255, 255, 220), (cx, y + 2), 4)

    # Taillight
    tail_color = (255, 30, 40) if is_braking else (190, 20, 25)
    pygame.draw.rect(surface, tail_color, (cx - 4, y + h - 3, 8, 3), border_radius=1)


def _draw_bugatti(surface, x, y, w, h, is_braking):
    """Procedurally draws the Bugatti Hypercar (Two-Tone French Blue & Deep Carbon Black)."""
    # Wide Racing Wheels
    wheel_w, wheel_h = 8, 18
    for wx, wy in [(x - 2, y + 16), (x + w - 6, y + 16), (x - 2, y + h - 26), (x + w - 6, y + h - 26)]:
        pygame.draw.rect(surface, (18, 20, 24), (wx, wy, wheel_w, wheel_h), border_radius=3)
        pygame.draw.circle(surface, (0, 220, 255), (wx + 4, wy + 9), 3)

    # Carbon Black Rear Section & Outer Sills
    pygame.draw.rect(surface, (22, 26, 34), (x, y + 20, w, h - 24), border_radius=12)

    # Signature Bugatti "C-Line" and French Racing Blue Body Center
    blue_color = (12, 90, 230)
    pygame.draw.polygon(surface, blue_color, [
        (x + 8, y + 4), (x + w - 8, y + 4),
        (x + w - 4, y + 35),
        (x + w - 9, y + 65),
        (x + 9, y + 65),
        (x + 4, y + 35)
    ])

    # Iconic Horseshoe Front Grille
    pygame.draw.arc(surface, (220, 225, 235), (x + w // 2 - 7, y + 1, 14, 12), 0, math.pi, 2)
    pygame.draw.rect(surface, (15, 18, 24), (x + w // 2 - 6, y + 2, 12, 6))

    # Four-eye LED Matrix Headlights
    for i in range(4):
        pygame.draw.rect(surface, (0, 240, 255), (x + 5 + i * 3, y + 4, 2, 3))
        pygame.draw.rect(surface, (0, 240, 255), (x + w - 16 + i * 3, y + 4, 2, 3))

    # Cockpit Glass & Engine Bay
    glass_color = (30, 42, 60)
    pygame.draw.polygon(surface, glass_color, [
        (x + 9, y + 38), (x + w - 9, y + 38),
        (x + w - 11, y + 22), (x + 11, y + 22)
    ])
    # W16 Engine Glass Cover
    pygame.draw.rect(surface, (25, 32, 45), (x + 14, y + 48, w - 28, 24), border_radius=4)
    for ey in range(y + 52, y + 70, 5):
        pygame.draw.line(surface, (180, 190, 210), (x + 18, ey), (x + w - 18, ey), 1)

    # Active Rear Carbon Wing
    pygame.draw.rect(surface, (16, 18, 24), (x + 2, y + h - 10, w - 4, 7), border_radius=2)

    # Continuous Full-Width LED Blade Taillight
    blade_color = (255, 40, 50) if is_braking else (220, 20, 30)
    blade_h = 4 if is_braking else 2
    pygame.draw.rect(surface, blade_color, (x + 4, y + h - 4, w - 8, blade_h), border_radius=1)


def _draw_ferrari(surface, x, y, w, h, is_braking):
    """Procedurally draws the Ferrari Scuderia (Rosso Corsa Red with Carbon Aero & Shields)."""
    # Wheels
    wheel_w, wheel_h = 7, 18
    for wx, wy in [(x - 2, y + 16), (x + w - 5, y + 16), (x - 2, y + h - 26), (x + w - 5, y + h - 26)]:
        pygame.draw.rect(surface, (20, 22, 26), (wx, wy, wheel_w, wheel_h), border_radius=3)
        pygame.draw.circle(surface, (255, 215, 0), (wx + 3, wy + 9), 2)  # Yellow center cap

    # Sculpted Body in Rosso Corsa Red
    red_color = (235, 24, 34)
    pygame.draw.polygon(surface, red_color, [
        (x + 10, y + 3), (x + w - 10, y + 3),
        (x + w - 3, y + 24),
        (x + w - 1, y + 65),
        (x + w - 4, y + h - 8),
        (x + 4, y + h - 8),
        (x + 1, y + 65),
        (x + 3, y + 24)
    ])

    # Front Carbon Aero Splitter
    pygame.draw.rect(surface, (24, 26, 30), (x + 6, y + 2, w - 12, 4), border_radius=2)

    # Sleek Slanted Headlights (White/Ice Blue)
    pygame.draw.polygon(surface, (255, 255, 235), [
        (x + 6, y + 8), (x + 12, y + 4), (x + 10, y + 14)
    ])
    pygame.draw.polygon(surface, (255, 255, 235), [
        (x + w - 6, y + 8), (x + w - 12, y + 4), (x + w - 10, y + 14)
    ])

    # Windshield and Cabin Glass
    glass_color = (32, 44, 60)
    pygame.draw.polygon(surface, glass_color, [
        (x + 8, y + 36), (x + w - 8, y + 36),
        (x + w - 11, y + 20), (x + 11, y + 20)
    ])
    # Scuderia Yellow Side Badges
    pygame.draw.circle(surface, (255, 215, 0), (x + 5, y + 34), 2)
    pygame.draw.circle(surface, (255, 215, 0), (x + w - 5, y + 34), 2)

    # Engine Bay Louvers
    pygame.draw.rect(surface, (28, 30, 36), (x + 12, y + 46, w - 24, 22), border_radius=3)
    for ly in range(y + 49, y + 66, 4):
        pygame.draw.line(surface, (235, 24, 34), (x + 14, ly), (x + w - 14, ly), 1)

    # Quad Round Taillights
    tail_color = (255, 40, 50) if is_braking else (190, 20, 25)
    r = 3 if not is_braking else 4
    pygame.draw.circle(surface, tail_color, (x + 9, y + h - 5), r)
    pygame.draw.circle(surface, tail_color, (x + 17, y + h - 5), r)
    pygame.draw.circle(surface, tail_color, (x + w - 17, y + h - 5), r)
    pygame.draw.circle(surface, tail_color, (x + w - 9, y + h - 5), r)


# Traffic Vehicle Types for Highway Obstacles
TRAFFIC_TYPES = [
    {
        "type": "sedan",
        "name": "Family Sedan",
        "width": 44,
        "height": 78,
        "speed_factor": 0.70,
        "color": (230, 140, 30),     # Sunset Orange
        "roof_color": (200, 115, 20)
    },
    {
        "type": "suv",
        "name": "Compact SUV",
        "width": 48,
        "height": 84,
        "speed_factor": 0.65,
        "color": (40, 120, 140),     # Deep Teal
        "roof_color": (30, 95, 110)
    },
    {
        "type": "van",
        "name": "Delivery Van",
        "width": 50,
        "height": 96,
        "speed_factor": 0.55,
        "color": (210, 215, 225),    # Commercial Silver
        "roof_color": (175, 180, 190)
    },
    {
        "type": "police",
        "name": "Highway Patrol",
        "width": 46,
        "height": 82,
        "speed_factor": 0.85,
        "color": (25, 28, 35),       # Black & White Patrol
        "roof_color": (240, 240, 245)
    },
    {
        "type": "coupe",
        "name": "Speed Coupe",
        "width": 44,
        "height": 76,
        "speed_factor": 0.90,
        "color": (160, 50, 200),     # Electric Violet
        "roof_color": (130, 35, 165)
    }
]


def draw_traffic_surface(traffic_type_dict, flash_counter=0):
    """Procedurally renders a traffic obstacle vehicle sprite."""
    w = traffic_type_dict["width"]
    h = traffic_type_dict["height"]
    vtype = traffic_type_dict["type"]
    base_color = traffic_type_dict["color"]
    roof_color = traffic_type_dict["roof_color"]

    surface = pygame.Surface((w + 14, h + 14), pygame.SRCALPHA)
    cx = (w + 14) // 2
    cy = (h + 14) // 2
    x = cx - w // 2
    y = cy - h // 2

    # Drop Shadow
    pygame.draw.rect(surface, (10, 12, 18, 85), (x + 2, y + 5, w, h), border_radius=6)

    # Wheels
    wheel_w, wheel_h = 6, 14
    for wx, wy in [(x - 2, y + 12), (x + w - 4, y + 12), (x - 2, y + h - 22), (x + w - 4, y + h - 22)]:
        pygame.draw.rect(surface, (25, 25, 30), (wx, wy, wheel_w, wheel_h), border_radius=2)

    # Body Shell
    body_rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, base_color, body_rect, border_radius=7)

    # Windows & Roof
    glass_color = (35, 45, 60)
    pygame.draw.rect(surface, glass_color, (x + 6, y + 18, w - 12, h - 36), border_radius=4)
    pygame.draw.rect(surface, roof_color, (x + 8, y + 26, w - 16, h - 52), border_radius=3)

    # Special Police Strobes
    if vtype == "police":
        # Flashing red and blue lightbar
        flash_state = (flash_counter // 8) % 2
        light_left = (255, 30, 40) if flash_state == 0 else (50, 60, 180)
        light_right = (40, 120, 255) if flash_state == 0 else (200, 30, 30)
        pygame.draw.rect(surface, light_left, (x + w // 2 - 10, y + h // 2 - 4, 8, 8), border_radius=2)
        pygame.draw.rect(surface, light_right, (x + w // 2 + 2, y + h // 2 - 4, 8, 8), border_radius=2)

    # Headlights (Front - top in 2D racing downwards)
    # Notice: In traffic moving downwards (or slower than player):
    # Front is at y=0, rear is at y=h
    pygame.draw.rect(surface, (255, 245, 200), (x + 4, y + 2, 7, 3), border_radius=1)
    pygame.draw.rect(surface, (255, 245, 200), (x + w - 11, y + 2, 7, 3), border_radius=1)

    # Taillights (Rear)
    pygame.draw.rect(surface, (200, 25, 30), (x + 4, y + h - 3, 8, 3), border_radius=1)
    pygame.draw.rect(surface, (200, 25, 30), (x + w - 12, y + h - 3, 8, 3), border_radius=1)

    return surface
