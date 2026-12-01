"""
player.py - Player Vehicle Entity, Controls Physics, and Visual Effects
Manages the player vehicle's movement, acceleration, lateral steering tilt,
hitbox calculation, exhaust smoke trails, and collision response.
"""

import math
import random
import pygame
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, ROAD_LEFT, ROAD_RIGHT,
    PLAYER_DEFAULT_Y, MIN_PLAYER_Y, MAX_PLAYER_Y, INITIAL_ROAD_SPEED
)
from src.vehicles import VEHICLE_CONFIGS, draw_vehicle_surface


class Particle:
    """Represents a particle for exhaust smoke or collision sparks."""

    def __init__(self, x, y, vx, vy, color, size, life):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.max_life = life
        self.life = life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0.5, self.size * 0.95)

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = int((self.life / self.max_life) * 200)
        p_surf = pygame.Surface((int(self.size * 2) + 2, int(self.size * 2) + 2), pygame.SRCALPHA)
        pygame.draw.circle(
            p_surf,
            (self.color[0], self.color[1], self.color[2], alpha),
            (int(self.size) + 1, int(self.size) + 1),
            int(self.size)
        )
        surface.blit(p_surf, (self.x - self.size, self.y - self.size))


class Player:
    """Player vehicle controller with arcade-realistic racing physics."""

    def __init__(self, vehicle_id="sports_car"):
        self.vehicle_id = vehicle_id
        self.load_vehicle(vehicle_id)

    def load_vehicle(self, vehicle_id):
        """Loads or reloads vehicle specifications and resets physics state."""
        self.vehicle_id = vehicle_id
        self.config = VEHICLE_CONFIGS.get(vehicle_id, VEHICLE_CONFIGS["sports_car"])

        # Vehicle Stats
        self.name = self.config["name"]
        self.width = self.config["width"]
        self.height = self.config["height"]
        self.max_speed = self.config["max_speed"]
        self.accel_rate = self.config["acceleration"]
        self.handling_rate = self.config["handling"]
        self.brake_rate = self.config["braking"]

        # Positioning & Physics
        self.x = float(SCREEN_WIDTH // 2)
        self.y = float(PLAYER_DEFAULT_Y)
        self.vx = 0.0
        self.speed = INITIAL_ROAD_SPEED  # Virtual speed (km/h scale factor)
        self.tilt_angle = 0.0            # Visual steering lean in degrees
        self.target_tilt = 0.0

        # Input states
        self.is_accelerating = False
        self.is_braking = False
        self.is_steering_left = False
        self.is_steering_right = False

        # Visual Effects
        self.particles = []
        self.sprite = draw_vehicle_surface(self.vehicle_id, self.width, self.height, is_braking=False)

    def handle_input(self, keys):
        """Reads keyboard input state."""
        self.is_accelerating = keys[pygame.K_UP] or keys[pygame.K_w]
        self.is_braking = keys[pygame.K_DOWN] or keys[pygame.K_s]
        self.is_steering_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        self.is_steering_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]

    def update(self, road, sound_manager=None):
        """Updates vehicle position, speed, physics, and particle trails."""
        # 1. Longitudinal Speed (Accelerate / Brake / Friction)
        if self.is_accelerating:
            self.speed += self.accel_rate
            # Gently nudge car slightly forward on acceleration
            if self.y > MIN_PLAYER_Y:
                self.y -= 0.6
        elif self.is_braking:
            self.speed -= self.brake_rate
            # Car shifts slightly back under heavy braking
            if self.y < MAX_PLAYER_Y:
                self.y += 1.0
            # Play brake skid sound
            if sound_manager and self.speed > 14.0:
                sound_manager.play_skid()
            # Leave tire skid marks on road
            if road and random.random() < 0.6:
                road.add_skid_mark(int(self.x - self.width // 4), int(self.y + self.height // 2), 4, 10)
                road.add_skid_mark(int(self.x + self.width // 4), int(self.y + self.height // 2), 4, 10)
        else:
            # Natural rolling friction
            friction = 0.06
            if self.speed > INITIAL_ROAD_SPEED:
                self.speed -= friction
            elif self.speed < INITIAL_ROAD_SPEED:
                self.speed += friction

            # Return gently toward default Y position
            if self.y < PLAYER_DEFAULT_Y:
                self.y += 0.4
            elif self.y > PLAYER_DEFAULT_Y:
                self.y -= 0.4

        # Clamp speed
        min_allowed_speed = 7.0
        self.speed = max(min_allowed_speed, min(self.max_speed, self.speed))

        # 2. Lateral Movement & Handling
        speed_factor = max(0.65, min(1.2, self.speed / 20.0))
        steer_power = self.handling_rate * speed_factor

        if self.is_steering_left and not self.is_steering_right:
            self.vx = -steer_power
            self.target_tilt = 6.0  # Visual tilt right (facing forward tilt)
        elif self.is_steering_right and not self.is_steering_left:
            self.vx = steer_power
            self.target_tilt = -6.0
        else:
            self.vx *= 0.70  # Smooth lateral deceleration
            self.target_tilt = 0.0

        # Apply lateral velocity
        self.x += self.vx

        # Smooth tilt interpolation
        self.tilt_angle += (self.target_tilt - self.tilt_angle) * 0.25

        # 3. Road Boundary Clamping & Off-road Penalty
        half_w = self.width // 2
        min_x = ROAD_LEFT + half_w - 4
        max_x = ROAD_RIGHT - half_w + 4

        # Shoulder grass penalty
        if self.x < ROAD_LEFT + half_w + 10 or self.x > ROAD_RIGHT - half_w - 10:
            # Rubbing against the curb/dirt shoulder -> speed penalty & skid
            self.speed = max(min_allowed_speed, self.speed - 0.25)
            if road and random.random() < 0.4:
                road.add_skid_mark(int(self.x), int(self.y + self.height // 2), 3, 6)

        self.x = max(min_x, min(max_x, self.x))
        self.y = max(MIN_PLAYER_Y, min(MAX_PLAYER_Y, self.y))

        # 4. Update Engine Audio Pitch
        if sound_manager:
            speed_ratio = (self.speed - min_allowed_speed) / (self.max_speed - min_allowed_speed)
            sound_manager.update_engine_pitch(speed_ratio)

        # 5. Exhaust Smoke Particles
        self._spawn_exhaust_particles()

        # Update active particles
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

    def _spawn_exhaust_particles(self):
        """Spawns exhaust smoke or nitro flame puffs from the rear pipes."""
        if random.random() < 0.75:
            rear_y = self.y + self.height // 2 - 2
            offsets = [-self.width // 4, self.width // 4] if self.vehicle_id != "bike" else [0]
            for off_x in offsets:
                px = self.x + off_x + random.uniform(-1.5, 1.5)
                py = rear_y + random.uniform(0, 3)
                p_vx = random.uniform(-0.4, 0.4)
                p_vy = random.uniform(1.5, 3.5)

                if self.is_accelerating and self.speed > self.max_speed * 0.8:
                    # Blue/Orange nitro flame puff at high boost
                    p_color = random.choice([(0, 220, 255), (255, 140, 20), (255, 230, 80)])
                    p_size = random.uniform(2.5, 4.0)
                    p_life = random.randint(12, 18)
                else:
                    # White/Gray exhaust smoke
                    p_color = (200, 205, 215)
                    p_size = random.uniform(1.8, 3.2)
                    p_life = random.randint(10, 16)

                self.particles.append(Particle(px, py, p_vx, p_vy, p_color, p_size, p_life))

    def trigger_crash_particles(self):
        """Creates a spectacular particle explosion upon crash."""
        crash_particles = []
        for _ in range(45):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2.0, 7.5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            color = random.choice([
                (255, 60, 40), (255, 180, 20), (255, 240, 60), (80, 85, 95)
            ])
            size = random.uniform(3.0, 6.5)
            life = random.randint(25, 45)
            crash_particles.append(Particle(self.x, self.y, vx, vy, color, size, life))
        self.particles.extend(crash_particles)

    def get_hitbox(self):
        """
        Returns a slightly inset bounding box for fair collision detection.
        Inset by 4px on horizontal and 6px on vertical edges.
        """
        inset_x = 4
        inset_y = 6
        return pygame.Rect(
            int(self.x - self.width // 2 + inset_x),
            int(self.y - self.height // 2 + inset_y),
            self.width - inset_x * 2,
            self.height - inset_y * 2
        )

    def draw(self, surface):
        """Renders exhaust particles and the vehicle sprite."""
        # 1. Exhaust particles behind vehicle
        for p in self.particles:
            p.draw(surface)

        # 2. Render Vehicle Sprite
        sprite = draw_vehicle_surface(
            self.vehicle_id, self.width, self.height,
            is_braking=self.is_braking,
            tilt_angle=self.tilt_angle
        )
        rect = sprite.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(sprite, rect)
