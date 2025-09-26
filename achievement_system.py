import pygame
import json
import os
from datetime import datetime
from utils import font_small, font_medium


class AchievementSystem:
    def __init__(self):
        self.achievements = {
            "first_blood": {
                "unlocked": False,
                "name": "Pierwsza Krew",
                "desc": "Pokonaj pierwszego wroga",
                "reward": 50,
                "icon": "💥",
            },
            "boss_slayer": {
                "unlocked": False,
                "name": "Pogromca Bossów",
                "desc": "Pokonaj pierwszego bossa",
                "reward": 200,
                "icon": "👑",
            },
            "math_master_10": {
                "unlocked": False,
                "name": "Mistrz Matematyki",
                "desc": "10 poprawnych odpowiedzi z rzędu",
                "reward": 100,
                "icon": "🧠",
            },
            "math_master_25": {
                "unlocked": False,
                "name": "Ekspert Matematyki",
                "desc": "25 poprawnych odpowiedzi z rzędu",
                "reward": 250,
                "icon": "🎓",
            },
            "survivor_5min": {
                "unlocked": False,
                "name": "Ocalony",
                "desc": "Przeżyj 5 minut w jednej grze",
                "reward": 150,
                "icon": "⏱️",
            },
            "perfect_dodge": {
                "unlocked": False,
                "name": "Unik Doskonały",
                "desc": "Pokonaj bossa bez otrzymania trafienia",
                "reward": 300,
                "icon": "🛡️",
            },
            "upgrade_collector": {
                "unlocked": False,
                "name": "Kolekcjoner",
                "desc": "Zbierz 5 upgrade'ów w jednej grze",
                "reward": 120,
                "icon": "⭐",
            },
            "combo_master": {
                "unlocked": False,
                "name": "Kombo Master",
                "desc": "Pokonaj 10 przeciwników w ciągu 15 sekund",
                "reward": 180,
                "icon": "⚡",
            },
            "zone_explorer": {
                "unlocked": False,
                "name": "Odkrywca",
                "desc": "Dotrzyj do 3 strefy",
                "reward": 400,
                "icon": "🌌",
            },
            "accuracy_90": {
                "unlocked": False,
                "name": "Snajper",
                "desc": "Miej 90% celności w grze (min. 20 strzałów)",
                "reward": 220,
                "icon": "🎯",
            },
        }

        self.earned_this_game = []
        self.stats = {
            "enemies_killed": 0,
            "bosses_killed": 0,
            "correct_answers_streak": 0,
            "max_correct_streak": 0,
            "game_start_time": 0,
            "upgrades_collected": 0,
            "last_kill_time": 0,
            "kill_streak": 0,
            "max_kill_streak": 0,
            "shots_fired": 0,
            "shots_hit": 0,
            "damage_taken_from_boss": 0,
            "current_boss_damage_taken": 0,
        }

        self.load_progress()

    def load_progress(self):
        """Wczytuje postęp achievementów z pliku"""
        try:
            if os.path.exists("achievements.json"):
                with open("achievements.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for achievement_id, achievement_data in data.get(
                        "achievements", {}
                    ).items():
                        if achievement_id in self.achievements:
                            self.achievements[achievement_id]["unlocked"] = (
                                achievement_data.get("unlocked", False)
                            )
        except Exception as e:
            print(f"Błąd wczytywania achievementów: {e}")

    def save_progress(self):
        """Zapisuje postęp achievementów do pliku"""
        try:
            data = {"achievements": {}, "last_saved": datetime.now().isoformat()}

            for achievement_id, achievement in self.achievements.items():
                data["achievements"][achievement_id] = {
                    "unlocked": achievement["unlocked"],
                    "unlocked_date": (
                        datetime.now().isoformat() if achievement["unlocked"] else None
                    ),
                }

            with open("achievements.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Błąd zapisywania achievementów: {e}")

    def reset_game_stats(self):
        """Resetuje statystyki dla nowej gry"""
        self.earned_this_game = []
        self.stats = {
            "enemies_killed": 0,
            "bosses_killed": 0,
            "correct_answers_streak": 0,
            "max_correct_streak": 0,
            "game_start_time": pygame.time.get_ticks(),
            "upgrades_collected": 0,
            "last_kill_time": 0,
            "kill_streak": 0,
            "max_kill_streak": 0,
            "shots_fired": 0,
            "shots_hit": 0,
            "damage_taken_from_boss": 0,
            "current_boss_damage_taken": 0,
        }

    def check_achievements(self, game_state, notification_system):
        """Sprawdza i odblokowuje achievementy"""
        current_time = pygame.time.get_ticks()

        # Pierwsza krew
        if (
            self.stats["enemies_killed"] >= 1
            and not self.achievements["first_blood"]["unlocked"]
        ):
            self.unlock("first_blood", notification_system)

        # Pogromca Bossów
        if (
            self.stats["bosses_killed"] >= 1
            and not self.achievements["boss_slayer"]["unlocked"]
        ):
            self.unlock("boss_slayer", notification_system)

        # Mistrz Matematyki (10 poprawnych z rzędu)
        if (
            self.stats["max_correct_streak"] >= 10
            and not self.achievements["math_master_10"]["unlocked"]
        ):
            self.unlock("math_master_10", notification_system)

        # Ekspert Matematyki (25 poprawnych z rzędu)
        if (
            self.stats["max_correct_streak"] >= 25
            and not self.achievements["math_master_25"]["unlocked"]
        ):
            self.unlock("math_master_25", notification_system)

        # Ocalony (5 minut)
        game_duration = (
            current_time - self.stats["game_start_time"]
        ) / 1000  # w sekundach
        if (
            game_duration >= 300 and not self.achievements["survivor_5min"]["unlocked"]
        ):  # 300 sekund = 5 minut
            self.unlock("survivor_5min", notification_system)

        # Unik Doskonały (boss bez trafienia)
        if (
            self.stats["bosses_killed"] > 0
            and self.stats["current_boss_damage_taken"] == 0
            and not self.achievements["perfect_dodge"]["unlocked"]
        ):
            self.unlock("perfect_dodge", notification_system)

        # Kolekcjoner (5 upgrade'ów)
        if (
            self.stats["upgrades_collected"] >= 5
            and not self.achievements["upgrade_collector"]["unlocked"]
        ):
            self.unlock("upgrade_collector", notification_system)

        # Kombo Master (10 killi w 15 sekund)
        if (
            self.stats["max_kill_streak"] >= 10
            and not self.achievements["combo_master"]["unlocked"]
        ):
            self.unlock("combo_master", notification_system)

        # Snajper (90% celności)
        if (
            self.stats["shots_fired"] >= 20
            and self.stats["shots_hit"] / self.stats["shots_fired"] >= 0.9
            and not self.achievements["accuracy_90"]["unlocked"]
        ):
            self.unlock("accuracy_90", notification_system)

    def unlock(self, achievement_id, notification_system):
        """Odblokowuje achievement i dodaje powiadomienie"""
        if (
            achievement_id in self.achievements
            and not self.achievements[achievement_id]["unlocked"]
        ):
            achievement = self.achievements[achievement_id]
            achievement["unlocked"] = True

            # Dodaj do listy zdobytych w tej grze
            self.earned_this_game.append(
                {
                    "id": achievement_id,
                    "name": achievement["name"],
                    "reward": achievement["reward"],
                    "icon": achievement["icon"],
                }
            )

            # Powiadomienie
            notification_system.add_notification(
                f"{achievement['icon']} ACHIEVEMENT: {achievement['name']} +{achievement['reward']} pkt!",
                (255, 215, 0),  # Złoty kolor
            )

            # Zapisz postęp
            self.save_progress()

            return achievement["reward"]
        return 0

    def get_earned_this_game(self):
        """Zwraca achievementy zdobyte w obecnej grze"""
        return self.earned_this_game

    def get_total_score_from_achievements(self):
        """Zwraca sumę punktów z wszystkich achievementów"""
        return sum(
            achievement["reward"]
            for achievement in self.achievements.values()
            if achievement["unlocked"]
        )

    def get_progress(self):
        """Zwraca postęp ogólny"""
        unlocked = sum(1 for a in self.achievements.values() if a["unlocked"])
        total = len(self.achievements)
        return unlocked, total, (unlocked / total) * 100 if total > 0 else 0

    def draw_achievement_list(self, surface, x, y, width, height):
        """Rysuje listę achievementów (do menu)"""
        # Tło
        bg_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, (30, 30, 50), bg_rect)
        pygame.draw.rect(surface, (100, 100, 200), bg_rect, 2)

        # Tytuł
        title = font_medium.render("OSIĄGNIĘCIA", True, (255, 215, 0))
        surface.blit(title, (x + width // 2 - title.get_width() // 2, y + 10))

        # Postęp
        unlocked, total, percentage = self.get_progress()
        progress_text = font_small.render(
            f"{unlocked}/{total} ({percentage:.1f}%)", True, (200, 200, 255)
        )
        surface.blit(
            progress_text, (x + width // 2 - progress_text.get_width() // 2, y + 40)
        )

        # Lista achievementów
        y_offset = 80
        for achievement_id, achievement in self.achievements.items():
            if y_offset + 40 > y + height - 10:
                break  # Nie mieszczą się więcej

            color = (100, 255, 100) if achievement["unlocked"] else (100, 100, 100)
            icon = achievement["icon"] if achievement["unlocked"] else "🔒"

            achievement_text = font_small.render(
                f"{icon} {achievement['name']} - {achievement['reward']} pkt",
                True,
                color,
            )
            surface.blit(achievement_text, (x + 20, y + y_offset))

            # Opis
            desc_text = font_small.render(achievement["desc"], True, (150, 150, 150))
            surface.blit(desc_text, (x + 20, y + y_offset + 20))

            y_offset += 50
