import pygame
from utils import font_large, font_medium, font_small


class GameOverScreen:
    def __init__(self, screen, score, achievement_system):
        self.screen = screen
        self.score = score
        self.achievement_system = achievement_system
        self.player_name = ""
        self.active = True
        self.cursor_visible = True
        self.cursor_timer = 0

    def draw(self):
        self.screen.fill((0, 0, 0))

        # Tytuł
        title = font_large.render("KONIEC GRY", True, (255, 0, 0))
        self.screen.blit(title, (400 - title.get_width() // 2, 50))

        # Wynik
        score_text = font_medium.render(f"Wynik: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (400 - score_text.get_width() // 2, 120))

        # Achievementy zdobyte w tej grze
        earned_achievements = self.achievement_system.get_earned_this_game()
        if earned_achievements:
            achievements_title = font_medium.render(
                "Zdobyte osiągnięcia:", True, (255, 215, 0)
            )
            self.screen.blit(
                achievements_title, (400 - achievements_title.get_width() // 2, 170)
            )

            for i, achievement in enumerate(earned_achievements):
                achievement_text = font_small.render(
                    f"• {achievement['icon']} {achievement['name']} +{achievement['reward']} pkt",
                    True,
                    (255, 255, 255),
                )
                self.screen.blit(
                    achievement_text,
                    (400 - achievement_text.get_width() // 2, 200 + i * 25),
                )

        # Pole na nazwę
        name_prompt = font_medium.render("Wprowadź swój nick:", True, (255, 255, 255))
        self.screen.blit(name_prompt, (400 - name_prompt.get_width() // 2, 300))

        name_bg = pygame.Rect(250, 330, 300, 50)
        pygame.draw.rect(self.screen, (50, 50, 50), name_bg)
        pygame.draw.rect(self.screen, (100, 100, 100), name_bg, 2)

        name_surface = font_medium.render(self.player_name, True, (255, 255, 255))
        self.screen.blit(name_surface, (260, 340))

        # Migający kursor
        self.cursor_timer = (self.cursor_timer + 1) % 60
        if self.cursor_timer < 30:
            cursor_x = 260 + name_surface.get_width()
            pygame.draw.line(
                self.screen, (255, 255, 255), (cursor_x, 340), (cursor_x, 370), 2
            )

        # Przycisk Enter
        if self.player_name:
            enter_text = font_small.render(
                "Naciśnij ENTER aby zapisać", True, (0, 255, 0)
            )
        else:
            enter_text = font_small.render("Wprowadź nazwę...", True, (150, 150, 150))
        self.screen.blit(enter_text, (400 - enter_text.get_width() // 2, 390))

        esc_text = font_small.render("Naciśnij ESC aby anulować", True, (150, 150, 150))
        self.screen.blit(esc_text, (400 - esc_text.get_width() // 2, 420))
