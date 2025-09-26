import pygame
import random
import math
import os

# Czcionki
pygame.init()
font_large = pygame.font.SysFont(None, 48)
font_medium = pygame.font.SysFont(None, 36)
font_small = pygame.font.SysFont(None, 24)

# Ścieżka do assets
ASSETS_PATH = "assets"


def load_image(filename, scale=1.0):
    """Ładuje obrazek z pliku i optionalnie skaluje"""
    try:
        image = pygame.image.load(os.path.join(ASSETS_PATH, filename)).convert_alpha()
        if scale != 1.0:
            new_size = (int(image.get_width() * scale), int(image.get_height() * scale))
            image = pygame.transform.scale(image, new_size)
        return image
    except:
        print(f"Błąd ładowania obrazka: {filename}")
        # Fallback - stworz prosty obrazek
        surface = pygame.Surface((40, 40), pygame.SRCALPHA)
        pygame.draw.rect(surface, (255, 0, 0), (0, 0, 40, 40))
        return surface


# Generator grafik - teraz ładuje z plików
def create_player_image():
    return load_image("player.png")


def create_enemy_image():
    return load_image("enemy.png")


def create_boss_image():
    return load_image("boss.png")


def create_bullet_image():
    return load_image("bullet.png")


def create_boss_bullet_image():
    return load_image("boss_bullet.png")


def create_laser_image():
    return load_image("laser.png")


def create_heart_image():
    return load_image("heart.png")


def create_upgrade_ball_image():
    return load_image("upgrade_ball.png")


def create_asteroid_image(asteroid_type=None):
    """Ładuje różne typy asteroid"""
    if asteroid_type is None:
        asteroid_type = random.randint(1, 10)
    
    filename = f"asteroid_{asteroid_type}.png"
    try:
        return load_image(f"asteroids/{filename}")
    except:
        # Fallback - proceduralna asteroida
        return create_procedural_asteroid(asteroid_type)

def create_procedural_asteroid(asteroid_type):
    """Tworzy proceduralną asteroidę jako fallback"""
    size = 30 + (asteroid_type % 3) * 10  # Różne rozmiary
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    
    # Różne kolory w zależności od typu
    colors = [
        (139, 69, 19),    # Brązowy
        (101, 67, 33),    # Ciemny brąz
        (169, 169, 169),  # Szary
        (105, 105, 105),  # Ciemny szary
        (139, 0, 0),      # Czerwono-brązowy
        (85, 107, 47),    # Oliwkowy
        (128, 128, 0),    # Oliwkowy żółty
        (47, 79, 79),     # Ciemny łupek
        (112, 128, 144),  # Łupek szary
        (119, 136, 153),  # Jasny łupek
    ]
    
    color = colors[asteroid_type % len(colors)]
    
    # Tworzymy nieregularny kształt
    points = []
    for i in range(12):
        angle = math.radians(i * 30)
        distance = size//2 + random.randint(-8, 8)
        x = size//2 + math.cos(angle) * distance
        y = size//2 + math.sin(angle) * distance
        points.append((x, y))
    
    pygame.draw.polygon(surface, color, points)
    
    # Dodaj kratery
    for _ in range(3 + asteroid_type % 4):
        crater_x = random.randint(5, size-5)
        crater_y = random.randint(5, size-5)
        crater_size = random.randint(2, 5)
        pygame.draw.circle(surface, (color[0]-30, color[1]-30, color[2]-30), 
                          (crater_x, crater_y), crater_size)
    
    return surface


def create_debris_image():
    return load_image("debris.png")


def draw_text_on_surface(surface, text, color=(255, 255, 255)):
    """Rysuje tekst na powierzchni centrując go"""
    text_surface = font_small.render(text, True, color)
    text_rect = text_surface.get_rect(
        center=(surface.get_width() // 2, surface.get_height() // 2)
    )
    surface.blit(text_surface, text_rect)
    return surface


def create_seamless_background():
    """Tworzy bezszwowe tło które można płynnie przewijać"""
    try:
        # Spróbuj załadować tło z pliku
        bg = load_image("background.png", 1.0)
        if bg.get_height() < 1200:
            # Rozciągnij tło jeśli jest za krótkie
            bg = pygame.transform.scale(bg, (800, 1200))
        return bg
    except:
        # Fallback - generuj proceduralne tło
        surface = pygame.Surface((800, 1200))
        surface.fill((10, 10, 30))

        # Gwiazdy
        for _ in range(300):
            x = random.randint(0, 800)
            y = random.randint(0, 1200)
            size = random.choice([1, 1, 1, 2, 2, 3])
            brightness = random.randint(150, 255)
            color = (brightness, brightness, brightness)
            pygame.draw.circle(surface, color, (x, y), size)

        return surface
