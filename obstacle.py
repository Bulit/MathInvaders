import pygame
import random
import os


class Obstacle(pygame.sprite.Sprite):
    def __init__(self, obstacle_type):
        super().__init__()
        self.type = obstacle_type
        self.original_image = None
        self.rotation = 0

        if obstacle_type == "asteroid":
            asteroid_type = random.randint(1, 10)
            image_path = os.path.join(
                "assets", "asteroids", f"asteroid_{asteroid_type}.png"
            )
            try:
                self.original_image = pygame.image.load(image_path).convert_alpha()
            except Exception as e:
                print("Błąd ładowania asteroidy:", e)
                self.original_image = pygame.Surface((40, 40), pygame.SRCALPHA)
                self.original_image.fill((200, 100, 50))
                pygame.draw.circle(self.original_image, (150, 75, 25), (20, 20), 15)

            scale = random.randint(32, 64)
            self.original_image = pygame.transform.scale(
                self.original_image, (scale, scale)
            )
            self.image = self.original_image.copy()

            self.speed = random.uniform(0.3, 0.8)
            self.health = 2 + (asteroid_type % 2)
            self.damage = 1 + (asteroid_type // 5)
            self.rotation_speed = random.choice([-2, -1, 1, 2])

        elif obstacle_type == "debris":
            debris_type = random.randint(1, 3)
            image_path = os.path.join("assets", "debris", f"debris_{debris_type}.png")
            try:
                self.original_image = pygame.image.load(image_path).convert_alpha()
            except Exception as e:
                print("Błąd ładowania debris:", e)
                # Lepszy fallback dla debris
                self.original_image = pygame.Surface((25, 25), pygame.SRCALPHA)
                self.original_image.fill((150, 150, 150))
                # Dodajemy charakterystyczny kształt debris
                pygame.draw.polygon(
                    self.original_image,
                    (180, 180, 180),
                    [(5, 5), (20, 10), (15, 20), (5, 15)],
                )

            scale = random.randint(16, 32)
            self.original_image = pygame.transform.scale(
                self.original_image, (scale, scale)
            )
            self.image = self.original_image.copy()

            self.speed = random.uniform(0.5, 1.2)
            self.health = 1
            self.damage = 1
            self.rotation_speed = random.choice([-4, -3, 3, 4])

        # Pozycja startowa
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, 800 - self.rect.width)
        self.rect.y = -self.rect.height

        # MASKĘ TWORZYMY DOPIERO PO UTWORZENIU OBRAZU!
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        # Poruszanie się w dół
        self.rect.y += self.speed

        # Rotacja
        self.rotation += self.rotation_speed
        if self.rotation_speed != 0:
            self.image = pygame.transform.rotate(self.original_image, self.rotation)
            old_center = self.rect.center
            self.rect = self.image.get_rect()
            self.rect.center = old_center
            # AKTUALIZUJ MASKĘ PO ROTACJI!
            self.mask = pygame.mask.from_surface(self.image)

        # Usuwanie gdy wyjdzie poza ekran
        if self.rect.top > 650:
            self.kill()
