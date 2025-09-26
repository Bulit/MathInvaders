import pygame
import random
from utils import (
    create_upgrade_ball_image,
    font_small,
    font_medium,
    draw_text_on_surface,
)


class AnswerBall(pygame.sprite.Sprite):
    def __init__(self, answer, is_correct, upgrade_type, pos, offset_x):
        super().__init__()
        self.answer = answer
        self.is_correct = is_correct
        self.upgrade_type = upgrade_type

        # Ładujemy bazowy obrazek
        self.base_image = create_upgrade_ball_image()
        self.image = self.base_image.copy()

        # Dodajemy tekst na kulce
        self.image = draw_text_on_surface(self.image, str(answer), (255, 0, 0))

        self.rect = self.image.get_rect()
        self.rect.centerx = pos[0] + offset_x
        self.rect.centery = pos[1]
        self.speed = 1
        self.applied = False
        
        # MASKĘ TWORZYMY DOPIERO PO UTWORZENIU OBRAZU!
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > 600:
            self.kill()


class UpgradePair:
    def __init__(self, enemy):
        self.problem_text = enemy.problem.text + " = ?"
        self.correct_result = enemy.problem.correct_result
        self.wrong_result = enemy.problem.wrong_result
        self.upgrade_type = f"upgrade_{random.randint(1000, 9999)}"
        self.position = enemy.rect.center
        self.balls = []
        self.create_balls()

    def create_balls(self):
        correct_on_left = random.choice([True, False])

        if correct_on_left:
            correct_ball = AnswerBall(
                self.correct_result, True, self.upgrade_type, self.position, -25
            )
            wrong_ball = AnswerBall(
                self.wrong_result, False, self.upgrade_type, self.position, 25
            )
        else:
            correct_ball = AnswerBall(
                self.correct_result, True, self.upgrade_type, self.position, 25
            )
            wrong_ball = AnswerBall(
                self.wrong_result, False, self.upgrade_type, self.position, -25
            )

        self.balls = [correct_ball, wrong_ball]

    def update(self):
        for ball in self.balls:
            ball.update()

    def draw(self, screen, offset_x=0, offset_y=0):
        """Rysuje problem matematyczny nad kulkami"""
        if self.balls:
            problem_text = font_medium.render(self.problem_text, True, (255, 255, 255))
            middle_x = (self.balls[0].rect.centerx + self.balls[1].rect.centerx) // 2
            screen.blit(
                problem_text,
                (
                    middle_x - problem_text.get_width() // 2 + offset_x,
                    self.balls[0].rect.y - 30 + offset_y,
                ),
            )

    def remove(self):
        for ball in self.balls:
            ball.kill()