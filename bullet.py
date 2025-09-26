import pygame
import math
from utils import create_bullet_image, create_boss_bullet_image, create_laser_image


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, damage, angle=0):
        super().__init__()
        self.image = create_bullet_image()
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = 10
        self.damage = damage
        self.angle = angle

    def update(self):
        angle_rad = math.radians(self.angle)
        dx = math.sin(angle_rad) * self.speed
        dy = -math.cos(angle_rad) * self.speed

        self.rect.x += dx
        self.rect.y += dy

        if (
            self.rect.bottom < 0
            or self.rect.top > 600
            or self.rect.right < 0
            or self.rect.left > 800
        ):
            self.kill()


class BossBullet(pygame.sprite.Sprite):
    def __init__(self, x, y, bullet_type="normal"):
        super().__init__()
        self.bullet_type = bullet_type
        self.start_x = x
        self.start_y = y

        if bullet_type == "normal":
            self.original_image = create_boss_bullet_image()  # Zachowaj oryginał
            self.damage = 2
        elif bullet_type == "laser":
            self.original_image = create_laser_image()
            self.damage = 3
        elif bullet_type == "spread":
            self.original_image = create_boss_bullet_image()
            self.damage = 1
        elif bullet_type == "spiral":
            self.original_image = create_boss_bullet_image()
            self.damage = 2

        self.image = self.original_image.copy()  # Kopia do wyświetlania
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed_x = 0
        self.speed_y = 6
        self.rotation = 0  # Aktualny kąt rotacji
        self.mask = pygame.mask.from_surface(self.image)

    def set_rotation(self, angle):
        """Ustawia rotację pocisku"""
        self.rotation = angle
        self.image = pygame.transform.rotate(
            self.original_image, -angle
        )  # Ujemny angle dla poprawnej orientacji
        self.rect = self.image.get_rect(center=self.rect.center)
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y

        # Automatyczna rotacja dla spiralnych pocisków
        if self.bullet_type == "spiral":
            self.rotation += 5
            self.image = pygame.transform.rotate(self.original_image, -self.rotation)
            self.rect = self.image.get_rect(center=self.rect.center)
            self.mask = pygame.mask.from_surface(self.image)

        if (
            self.rect.bottom < 0
            or self.rect.top > 600
            or self.rect.right < 0
            or self.rect.left > 800
        ):
            self.kill()