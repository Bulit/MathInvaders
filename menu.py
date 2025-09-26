import pygame
import os
from achievement_system import AchievementSystem
from game import Game
from ranking import Ranking
from utils import font_large, font_medium, font_small


class DifficultyMenu:
    def __init__(self, screen):
        self.screen = screen
        self.options = [
            "Łatwy - Dodawanie i Odejmowanie",
            "Średni - Mnożenie",
            "Trudny - Dzielenie",
            "Bardzo Trudny - Wszystko",
            "Powrót",
        ]
        self.selected = 0
        self.difficulty_levels = {
            0: ["addition", "subtraction"],
            1: ["multiplication"],
            2: ["division"],
            3: ["addition", "subtraction", "multiplication", "division"],
        }

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % len(self.options)
                    elif event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % len(self.options)
                    elif event.key == pygame.K_RETURN:
                        if self.selected == 4:
                            return None
                        else:
                            return self.difficulty_levels[self.selected]

            self.draw()
            pygame.display.flip()
            pygame.time.delay(30)

    def draw(self):
        self.screen.fill((0, 0, 0))
        title = font_large.render("Wybierz Poziom Trudności", True, (255, 255, 255))
        self.screen.blit(title, (400 - title.get_width() // 2, 50))

        for i, option in enumerate(self.options):
            color = (0, 255, 0) if i == self.selected else (255, 255, 255)
            text = font_medium.render(option, True, color)
            self.screen.blit(text, (400 - text.get_width() // 2, 150 + i * 50))


class MainMenu:
    def __init__(self, screen):
        self.screen = screen
        self.options = ["Nowa Gra", "Ranking", "Osiągnięcia", "Wyjście"]  # DODANO
        self.selected = 0
        self.ranking = Ranking()
        self.achievement_system = AchievementSystem()  # DODANO

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 0
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % len(self.options)
                    elif event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % len(self.options)
                    elif event.key == pygame.K_RETURN:
                        if self.options[self.selected] == "Nowa Gra":
                            difficulty_menu = DifficultyMenu(self.screen)
                            problem_types = difficulty_menu.run()
                            if problem_types:
                                game = Game(self.screen, problem_types)
                                score, player_name, achievements = (
                                    game.run()
                                )  # ZMIENIONE
                                if score > 0:
                                    name = player_name if player_name else "Gracz"
                                    self.ranking.add_score(name, score)
                        elif self.options[self.selected] == "Ranking":
                            self.show_ranking()
                        elif self.options[self.selected] == "Osiągnięcia":  # DODANO
                            self.show_achievements()
                        elif self.options[self.selected] == "Wyjście":
                            return 0

            self.draw()
            pygame.display.flip()
            pygame.time.delay(30)

    def show_achievements(self):
        """Pokazuje ekran z achievementami"""
        showing = True
        while showing:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                        showing = False

            self.screen.fill((0, 0, 0))

            # Tytuł
            title = font_large.render("OSIĄGNIĘCIA", True, (255, 215, 0))
            self.screen.blit(title, (400 - title.get_width() // 2, 30))

            # Rysuj listę achievementów
            self.achievement_system.draw_achievement_list(self.screen, 50, 80, 700, 500)

            # Instrukcja powrotu
            back_text = font_small.render(
                "Naciśnij ESC lub ENTER aby wrócić", True, (255, 255, 255)
            )
            self.screen.blit(back_text, (400 - back_text.get_width() // 2, 550))

            pygame.display.flip()
            pygame.time.delay(30)

    def draw(self):
        self.screen.fill((0, 0, 0))
        title = font_large.render("Math Invaders", True, (255, 255, 255))
        self.screen.blit(title, (400 - title.get_width() // 2, 100))

        for i, option in enumerate(self.options):
            color = (0, 255, 0) if i == self.selected else (255, 255, 255)
            text = font_medium.render(option, True, color)
            self.screen.blit(text, (400 - text.get_width() // 2, 200 + i * 50))

    def show_ranking(self):
        ranking_data = self.ranking.get_top_scores()

        showing_ranking = True
        while showing_ranking:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN:
                        showing_ranking = False

            self.screen.fill((0, 0, 0))
            title = font_large.render("Ranking", True, (255, 255, 255))
            self.screen.blit(title, (400 - title.get_width() // 2, 50))

            if not ranking_data:
                no_scores = font_medium.render("Brak wyników", True, (255, 255, 255))
                self.screen.blit(no_scores, (400 - no_scores.get_width() // 2, 150))
            else:
                for i, score_data in enumerate(ranking_data):
                    score_text = font_medium.render(
                        f"{i+1}. {score_data['name']}: {score_data['score']}",
                        True,
                        (255, 255, 255),
                    )
                    self.screen.blit(
                        score_text, (400 - score_text.get_width() // 2, 150 + i * 40)
                    )

            back_text = font_small.render(
                "Naciśnij ESC lub ENTER aby wrócić", True, (255, 255, 255)
            )
            self.screen.blit(back_text, (400 - back_text.get_width() // 2, 550))

            pygame.display.flip()
            pygame.time.delay(30)
