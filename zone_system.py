import pygame
from utils import font_large


class ZoneSystem:
    def __init__(self):
        self.current_zone = 1
        self.zone_colors = [
            (10, 10, 30),  # Strefa 1 - ciemny niebieski
            (20, 5, 40),  # Strefa 2 - fioletowy
            (5, 20, 15),  # Strefa 3 - zielonkawy
            (40, 10, 10),  # Strefa 4 - czerwonawy
            (10, 20, 30),  # Strefa 5 - niebiesko-zielony
            (30, 10, 20),  # Strefa 6 - różowy
        ]
        self.zone_names = [
            "Sektor Alfa",
            "Sektor Beta",
            "Sektor Gamma",
            "Sektor Delta",
            "Sektor Epsilon",
            "Sektor Omega",
        ]
        self.transition_active = False
        self.transition_timer = 0
        self.transition_duration = 120  # 2 sekundy

    def check_zone_transition(self, boss_just_died):
        """Sprawdza czy powinno nastąpić przejście strefy"""
        if boss_just_died and not self.transition_active:
            self.current_zone += 1
            self.transition_active = True
            self.transition_timer = 0
            print(f"Przejście do strefy {self.current_zone}: {self.get_zone_name()}")
            return True
        return False

    def update(self):
        """Aktualizuje przejście między strefami"""
        if self.transition_active:
            self.transition_timer += 1
            if self.transition_timer >= self.transition_duration:
                self.transition_active = False
                print("Przejście strefy zakończone")
            return True
        return False

    def get_background_color(self):
        """Zwraca kolor tła z uwzględnieniem przejścia"""
        base_color = self.zone_colors[(self.current_zone - 1) % len(self.zone_colors)]

        if self.transition_active:
            progress = self.transition_timer / self.transition_duration

            if progress < 0.3:
                # Faza 1: Rozjaśnianie do białego
                factor = progress / 0.3
                return (
                    int(base_color[0] + (255 - base_color[0]) * factor),
                    int(base_color[1] + (255 - base_color[1]) * factor),
                    int(base_color[2] + (255 - base_color[2]) * factor),
                )
            elif progress < 0.7:
                # Faza 2: Biały ekran
                return (255, 255, 255)
            else:
                # Faza 3: Przyciemnianie do nowego koloru
                factor = (progress - 0.7) / 0.3
                next_zone_index = self.current_zone % len(self.zone_colors)
                next_color = self.zone_colors[next_zone_index]
                return (
                    int(255 + (next_color[0] - 255) * factor),
                    int(255 + (next_color[1] - 255) * factor),
                    int(255 + (next_color[2] - 255) * factor),
                )

        return base_color

    def get_zone_name(self):
        """Zwraca nazwę aktualnej strefy"""
        return self.zone_names[(self.current_zone - 1) % len(self.zone_names)]

    def get_zone_info(self):
        """Zwraca informacje o strefie do wyświetlenia"""
        return {
            "name": self.get_zone_name(),
            "number": self.current_zone,
            "in_transition": self.transition_active,
            "transition_progress": (
                self.transition_timer / self.transition_duration
                if self.transition_active
                else 0
            ),
        }
