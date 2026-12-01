"""
score.py - Live Scoring Engine, Distance Tracking, and Combo Multipliers
Calculates real-time racing scores, distance travelled, speed multipliers,
and near-miss overtake bonuses.
"""

from src.config import (
    BASE_SCORE_RATE, DISTANCE_SCORE_FACTOR, NEAR_MISS_BONUS, COMBO_TIMEOUT
)


class ScoreNotification:
    """Animated text popup for near miss bonuses."""

    def __init__(self, text, x, y, color=(255, 220, 40)):
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.alpha = 255
        self.life = 60

    def update(self):
        self.y -= 1.2
        self.life -= 1
        self.alpha = max(0, int((self.life / 60) * 255))

    def is_alive(self):
        return self.life > 0


class ScoreManager:
    """Handles distance accumulation, score calculation, and near-miss bonuses."""

    def __init__(self):
        self.reset()

    def reset(self):
        """Resets all metrics for a new game session."""
        self.score = 0.0
        self.distance = 0.0          # in meters
        self.survival_frames = 0
        self.near_miss_count = 0
        self.combo = 0
        self.combo_timer = 0
        self.notifications = []

    def update(self, player_speed, player_x=500, player_y=500):
        """
        Updates distance and score per frame.
        player_speed is in virtual units (~1 unit ≈ 9 km/h, 1 frame ≈ 1/60 s).
        """
        self.survival_frames += 1

        # Calculate distance in meters
        # speed * 0.45 meters per frame at 60 FPS
        meters_this_frame = player_speed * 0.45
        self.distance += meters_this_frame

        # Score accumulation:
        # Base survival points + Speed bonus (traveling fast pays more!)
        speed_factor = max(1.0, player_speed / 14.0)
        points_this_frame = BASE_SCORE_RATE * speed_factor + (meters_this_frame * DISTANCE_SCORE_FACTOR)
        self.score += points_this_frame

        # Combo Timer countdown
        if self.combo_timer > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.combo = 0

        # Update animated notifications
        for notif in self.notifications:
            notif.update()
        self.notifications = [n for n in self.notifications if n.is_alive()]

    def record_near_miss(self, player_x=500, player_y=500):
        """Awards near-miss bonus points and increments the active combo."""
        self.near_miss_count += 1
        self.combo += 1
        self.combo_timer = COMBO_TIMEOUT

        # Multiplier scales with combo
        multiplier = min(5, self.combo)
        awarded_points = NEAR_MISS_BONUS * multiplier
        self.score += awarded_points

        # Spawn notification text
        if multiplier > 1:
            msg = f"NEAR MISS! {multiplier}x COMBO (+{awarded_points})"
            color = (255, 120, 30)
        else:
            msg = f"NEAR MISS! +{awarded_points}"
            color = (0, 240, 255)

        self.notifications.append(ScoreNotification(msg, player_x, player_y - 40, color))

    def get_display_score(self):
        """Returns integer score for HUD."""
        return int(self.score)

    def get_display_distance(self):
        """Formats distance into meters or kilometers string."""
        if self.distance >= 1000.0:
            return f"{self.distance / 1000.0:.2f} km"
        return f"{int(self.distance)} m"

    def get_virtual_speed_kmh(self, speed_value):
        """Converts internal speed value to virtual km/h reading."""
        # Scale: speed 12.0 ≈ 110 km/h, speed 35.0 ≈ 340 km/h
        kmh = int(speed_value * 9.5)
        return kmh
