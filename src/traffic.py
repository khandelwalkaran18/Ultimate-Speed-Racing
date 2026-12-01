"""
traffic.py - Enemy Traffic Spawner, Obstacle AI, and Collision Detection
Manages autonomous highway traffic vehicles across multiple lanes, handles
progressive difficulty scaling, near-miss detection, and fair hitboxes.
"""

import random
import pygame
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, ROAD_WIDTH, ROAD_LEFT, ROAD_RIGHT,
    NUM_LANES, LANE_WIDTH, LANE_CENTERS,
    INITIAL_SPAWN_INTERVAL, MIN_SPAWN_INTERVAL, SPAWN_DIFFICULTY_RATE,
    NEAR_MISS_DISTANCE
)
from src.vehicles import TRAFFIC_TYPES, draw_traffic_surface


class TrafficCar:
    """Represents a single autonomous highway obstacle car."""

    def __init__(self, lane_index, traffic_type_dict, y_pos=-120):
        self.lane_index = lane_index
        self.type_dict = traffic_type_dict
        self.width = traffic_type_dict["width"]
        self.height = traffic_type_dict["height"]
        self.type_name = traffic_type_dict["type"]

        # Position
        self.x = float(LANE_CENTERS[lane_index])
        self.y = float(y_pos)

        # Speed: Traffic travels forward in the same direction, but slower than player
        # base_speed is the obstacle's own forward velocity
        base_speed = 9.0 + random.uniform(-1.0, 2.0)
        self.speed = base_speed * traffic_type_dict["speed_factor"]

        # State tracking
        self.flash_counter = random.randint(0, 100)
        self.near_miss_awarded = False

        # Pre-render sprite
        self.sprite = draw_traffic_surface(self.type_dict, self.flash_counter)

    def update(self, player_speed):
        """
        Updates position based on player's relative speed.
        Since camera scrolls with the player's speed, the obstacle's
        downward screen speed is (player_speed - self.speed).
        """
        relative_speed = player_speed - self.speed
        self.y += relative_speed

        self.flash_counter += 1
        if self.type_name == "police" and self.flash_counter % 8 == 0:
            self.sprite = draw_traffic_surface(self.type_dict, self.flash_counter)

    def get_hitbox(self):
        """
        Returns an inset bounding box for fair collision detection.
        Inset by 4px on horizontal and 5px on vertical edges.
        """
        inset_x = 4
        inset_y = 5
        return pygame.Rect(
            int(self.x - self.width // 2 + inset_x),
            int(self.y - self.height // 2 + inset_y),
            self.width - inset_x * 2,
            self.height - inset_y * 2
        )

    def is_off_screen(self):
        """Checks if vehicle has passed below or drifted too far above."""
        return self.y > SCREEN_HEIGHT + 140 or self.y < -300

    def draw(self, surface):
        """Renders the obstacle vehicle."""
        rect = self.sprite.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(self.sprite, rect)


class EnemyTraffic:
    """Manages traffic spawning, dynamic difficulty scaling, and collision checks."""

    def __init__(self):
        self.cars = []
        self.spawn_timer = 0
        self.spawn_interval = float(INITIAL_SPAWN_INTERVAL)
        self.difficulty_level = 1.0
        self.frame_counter = 0

    def reset(self):
        """Resets traffic for a fresh race."""
        self.cars.clear()
        self.spawn_timer = 0
        self.spawn_interval = float(INITIAL_SPAWN_INTERVAL)
        self.difficulty_level = 1.0
        self.frame_counter = 0

    def update(self, player, sound_manager=None, score_manager=None):
        """
        Updates all traffic vehicles, checks collisions and near-misses,
        and dynamically spawns new traffic with increasing difficulty.
        Returns: (bool collided, TrafficCar collided_car)
        """
        self.frame_counter += 1

        # 1. Progressive Difficulty Scaling
        # Spawning frequency increases over time
        self.spawn_interval = max(
            MIN_SPAWN_INTERVAL,
            INITIAL_SPAWN_INTERVAL - (self.frame_counter * SPAWN_DIFFICULTY_RATE * 100)
        )
        self.difficulty_level = 1.0 + (self.frame_counter / 1800.0)  # +1.0 per 30 seconds

        # 2. Spawning New Traffic
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            self._attempt_spawn()

        # 3. Update Existing Traffic
        collided = False
        collided_car = None
        player_hitbox = player.get_hitbox()

        for car in self.cars:
            car.update(player.speed)

            # Check Collision
            if not collided and player_hitbox.colliderect(car.get_hitbox()):
                collided = True
                collided_car = car

            # Check Near Miss (Close overtake without collision)
            if not car.near_miss_awarded and not collided:
                # Car must be roughly alongside player vertically
                y_dist = abs(player.y - car.y)
                x_dist = abs(player.x - car.x)
                min_safe_x = (player.width + car.width) // 2

                if y_dist < (player.height // 2 + car.height // 2) and x_dist < (min_safe_x + NEAR_MISS_DISTANCE):
                    # Trigger near miss bonus
                    car.near_miss_awarded = True
                    if score_manager:
                        score_manager.record_near_miss()
                    if sound_manager:
                        sound_manager.play("near_miss")

        # 4. Remove Off-screen Traffic
        self.cars = [c for c in self.cars if not c.is_off_screen()]

        return collided, collided_car

    def _attempt_spawn(self):
        """Picks a smart lane to spawn an obstacle without overlapping existing cars."""
        # Check occupied lanes near the top
        occupied_lanes = set()
        for car in self.cars:
            if car.y < 80:
                occupied_lanes.add(car.lane_index)

        # Available lanes
        available_lanes = [i for i in range(NUM_LANES) if i not in occupied_lanes]

        # Ensure we never block all lanes completely so the player always has an escape path!
        if available_lanes:
            lane = random.choice(available_lanes)
            car_type = random.choice(TRAFFIC_TYPES)
            new_car = TrafficCar(lane, car_type, y_pos=-random.randint(90, 160))
            self.cars.append(new_car)

    def draw(self, surface):
        """Draws all active traffic vehicles."""
        for car in self.cars:
            car.draw(surface)
