import pygame
from bullet import Bullet
from utils import create_player_image


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = create_player_image()
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.rect.centerx = 400
        self.rect.bottom = 500
        self.speed = 8
        self.health = 10
        self.fire_rate = 0.2
        self.last_shot = 0
        self.damage = 1
        self.shot_count = 1
        self.shot_spread = 0
        self.space_pressed = False

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < 800:
            self.rect.x += self.speed
        if keys[pygame.K_UP] and self.rect.top > 0:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] and self.rect.bottom < 600:
            self.rect.y += self.speed

        self.space_pressed = keys[pygame.K_SPACE]

    def shoot(self, bullets, current_time):
        if self.space_pressed and current_time - self.last_shot > self.fire_rate * 1000:
            self.last_shot = current_time
            
            # Ustaw pozycję startową pocisków bliżej statku
            bullet_y = self.rect.centery - 30  # 30 pikseli wyżej od środka statku

            if self.shot_count == 1:
                bullet = Bullet(self.rect.centerx, bullet_y, self.damage)
                bullets.add(bullet)
            else:
                if self.shot_count % 2 == 1:
                    bullet = Bullet(self.rect.centerx, bullet_y, self.damage)
                    bullets.add(bullet)

                    for i in range(1, self.shot_count // 2 + 1):
                        angle = i * self.shot_spread
                        bullet_left = Bullet(
                            self.rect.centerx, bullet_y, self.damage, angle
                        )
                        bullet_right = Bullet(
                            self.rect.centerx, bullet_y, self.damage, -angle
                        )
                        bullets.add(bullet_left, bullet_right)
                else:
                    for i in range(self.shot_count):
                        angle = (i - self.shot_count / 2 + 0.5) * self.shot_spread
                        bullet = Bullet(
                            self.rect.centerx, bullet_y, self.damage, angle
                        )
                        bullets.add(bullet)

            return True
        return False