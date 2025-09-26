import pygame
import random
import math
from bullet import BossBullet
from utils import create_boss_image


class Boss(pygame.sprite.Sprite):
    def __init__(self, level, player):
        super().__init__()
        self.image = create_boss_image()
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.rect.centerx = 400
        self.rect.y = -100
        self.speed = 3
        self.health = (20 + level * 5) * 3  # ZWIĘKSZONE x3
        self.max_health = self.health
        self.last_shot = 0
        self.shoot_timer = 0
        self.movement_timer = 0
        self.direction_x = random.choice([-1, 1])
        self.direction_y = random.choice([-1, 1])
        self.level = level
        self.attack_pattern = 0
        self.attack_timer = 0
        self.spiral_angle = 0
        self.has_spawned = False
        self.movement_boundary = 50
        self.player = player

    def update(self, current_time, boss_bullets):
        if not self.has_spawned:
            if self.rect.y < 100:
                self.rect.y += self.speed
            else:
                self.has_spawned = True
                self.direction_x = random.choice([-1, 1])
                self.direction_y = random.choice([-1, 1])
        else:
            self.movement_timer += 1

            if self.movement_timer > 120:
                self.direction_x = random.choice([-1, 1])
                self.direction_y = random.choice([-1, 1])
                self.movement_timer = 0

            self.rect.x += self.speed * self.direction_x
            self.rect.y += self.speed * self.direction_y

            if self.rect.left < self.movement_boundary:
                self.rect.left = self.movement_boundary
                self.direction_x = 1
            elif self.rect.right > 750:
                self.rect.right = 750
                self.direction_x = -1

            if self.rect.top < self.movement_boundary:
                self.rect.top = self.movement_boundary
                self.direction_y = 1
            elif self.rect.bottom > 450:
                self.rect.bottom = 450
                self.direction_y = -1

        self.shoot_timer += 1
        if self.shoot_timer > 50 - self.level:
            self.shoot(boss_bullets, current_time)
            self.shoot_timer = 0

        self.attack_timer += 1
        if self.attack_timer > 300:
            self.attack_pattern = (self.attack_pattern + 1) % 4
            self.attack_timer = 0

    def shoot(self, boss_bullets, current_time):
        player_center_x = self.player.rect.centerx
        player_center_y = self.player.rect.centery
        boss_center_x = self.rect.centerx
        boss_center_y = self.rect.centery

        dx = player_center_x - boss_center_x
        dy = player_center_y - boss_center_y

        length = math.sqrt(dx * dx + dy * dy)
        if length > 0:
            dx /= length
            dy /= length

        if self.attack_pattern == 0:
            # Normalny atak - pocisk celujący w gracza z rotacją
            bullet = BossBullet(self.rect.centerx, self.rect.bottom, "normal")
            bullet.speed_x = dx * 7
            bullet.speed_y = dy * 7
            # Oblicz kąt rotacji w stopniach
            angle = (
                math.degrees(math.atan2(dy, dx)) + 90
            )  # +90 bo rakieta skierowana w dół
            bullet.set_rotation(angle)
            boss_bullets.add(bullet)

        elif self.attack_pattern == 1:
            # Atak spread - kilka pocisków celujących w gracza
            for i in range(-1, 2):
                spread_dx = dx + i * 0.2
                spread_dy = dy
                spread_length = math.sqrt(spread_dx * spread_dx + spread_dy * spread_dy)
                if spread_length > 0:
                    spread_dx /= spread_length
                    spread_dy /= spread_length

                bullet = BossBullet(self.rect.centerx, self.rect.bottom, "spread")
                bullet.speed_x = spread_dx * 6
                bullet.speed_y = spread_dy * 6
                angle = math.degrees(math.atan2(spread_dy, spread_dx)) + 90
                bullet.set_rotation(angle)
                boss_bullets.add(bullet)

        elif self.attack_pattern == 2:
            # Atak laser - szybkie pociski (bez rotacji, lecą prosto w dół)
            bullet1 = BossBullet(self.rect.left + 20, self.rect.bottom, "laser")
            bullet1.speed_x = 0
            bullet1.speed_y = 10
            bullet1.set_rotation(0)  # 0° = prosto w dół
            boss_bullets.add(bullet1)

            bullet2 = BossBullet(self.rect.right - 20, self.rect.bottom, "laser")
            bullet2.speed_x = 0
            bullet2.speed_y = 10
            bullet2.set_rotation(0)
            boss_bullets.add(bullet2)

        elif self.attack_pattern == 3:
            # Atak spiralny
            self.spiral_angle += 20
            for i in range(3):
                angle_rad = math.radians(self.spiral_angle + i * 120)
                spiral_dx = math.cos(angle_rad) * 0.5
                spiral_dy = math.sin(angle_rad) * 0.5 + 0.5

                bullet = BossBullet(self.rect.centerx, self.rect.centery, "spiral")
                bullet.speed_x = spiral_dx * 4
                bullet.speed_y = spiral_dy * 4
                spiral_angle = math.degrees(math.atan2(spiral_dy, spiral_dx)) + 90
                bullet.set_rotation(spiral_angle)
                boss_bullets.add(bullet)

            # Dodatkowy pocisk celujący w gracza
            target_bullet = BossBullet(self.rect.centerx, self.rect.centery, "normal")
            target_bullet.speed_x = dx * 6
            target_bullet.speed_y = dy * 6
            angle = math.degrees(math.atan2(dy, dx)) + 90
            target_bullet.set_rotation(angle)
            boss_bullets.add(target_bullet)
