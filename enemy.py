import pygame
import random
from math_problem import MathProblem
from utils import create_enemy_image


class Enemy(pygame.sprite.Sprite):
    def __init__(self, problem_type, difficulty):
        super().__init__()
        self.image = create_enemy_image()
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.rect.x = random.randint(0, 760)
        self.rect.y = random.randint(-100, -40)
        self.speed = random.randint(2, 4)
        self.problem = MathProblem(problem_type, difficulty)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > 600:
            self.kill()
