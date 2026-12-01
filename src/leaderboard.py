"""
leaderboard.py - Persistent High Score Leaderboard System
Saves, loads, sorts, and queries top player records using persistent JSON storage.
Supports all-time rankings, top 5 display, and personal best tracking.
"""

import json
import os
from datetime import datetime
from src.config import HIGHSCORES_FILE, DATA_DIR


DEFAULT_LEADERBOARD = [
    {"username": "SpeedDemon", "score": 18500, "vehicle": "Bugatti", "distance": "3.8 km", "date": "2026-01-10"},
    {"username": "ApexRacer", "score": 14200, "vehicle": "Ferrari", "distance": "3.1 km", "date": "2026-01-11"},
    {"username": "TurboGhost", "score": 11800, "vehicle": "Bike", "distance": "2.6 km", "date": "2026-01-12"},
    {"username": "DriftKing", "score": 8900, "vehicle": "Normal Sports Car", "distance": "2.0 km", "date": "2026-01-13"},
    {"username": "RoadTitan", "score": 6400, "vehicle": "Truck", "distance": "1.5 km", "date": "2026-01-14"}
]


class Leaderboard:
    """Manages high scores, JSON serialization, and player statistics."""

    def __init__(self, file_path=HIGHSCORES_FILE):
        self.file_path = file_path
        self.scores = []
        self.load()

    def load(self):
        """Loads scores from the JSON file, or seeds defaults if file does not exist."""
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)

        if not os.path.exists(self.file_path):
            self.scores = list(DEFAULT_LEADERBOARD)
            self.save()
            return

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    self.scores = data
                else:
                    self.scores = list(DEFAULT_LEADERBOARD)
        except Exception as e:
            print(f"[Leaderboard] Notice: Could not read {self.file_path} ({e}), initializing defaults.")
            self.scores = list(DEFAULT_LEADERBOARD)
            self.save()

        self._sort_scores()

    def save(self):
        """Writes current scores to the persistent JSON file."""
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        try:
            self._sort_scores()
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.scores, f, indent=4)
        except Exception as e:
            print(f"[Leaderboard] Error saving high scores: {e}")

    def _sort_scores(self):
        """Sorts scores descending by score value."""
        self.scores.sort(key=lambda s: s.get("score", 0), reverse=True)

    def add_score(self, username, score, vehicle_name, distance_str):
        """
        Records a new game score, updates persistent storage, and checks rank.
        Returns: dict {"is_personal_best": bool, "is_new_high": bool, "rank": int}
        """
        clean_user = username.strip() if username.strip() else "Racer"
        int_score = int(score)

        # Check existing personal best before adding
        prev_best = self.get_personal_best(clean_user)
        all_time_high = self.get_highest_score()

        is_new_high = int_score > all_time_high
        is_personal_best = prev_best == 0 or int_score > prev_best

        # Append new record
        new_entry = {
            "username": clean_user,
            "score": int_score,
            "vehicle": vehicle_name,
            "distance": distance_str,
            "date": datetime.now().strftime("%Y-%m-%d")
        }
        self.scores.append(new_entry)
        self._sort_scores()
        self.save()

        # Find new rank
        rank = 1
        for idx, entry in enumerate(self.scores):
            if entry is new_entry:
                rank = idx + 1
                break

        return {
            "is_personal_best": is_personal_best,
            "is_new_high": is_new_high,
            "rank": rank,
            "previous_best": prev_best
        }

    def get_top_scores(self, limit=5):
        """Returns the top N high score entries."""
        self._sort_scores()
        return self.scores[:limit]

    def get_highest_score(self):
        """Returns the highest score on the leaderboard."""
        if not self.scores:
            return 0
        return self.scores[0].get("score", 0)

    def get_personal_best(self, username):
        """Returns the highest score recorded by a specific player."""
        clean_user = username.strip().lower()
        if not clean_user:
            return 0

        best = 0
        for entry in self.scores:
            if entry.get("username", "").strip().lower() == clean_user:
                score = entry.get("score", 0)
                if score > best:
                    best = score
        return best
