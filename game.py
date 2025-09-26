import pygame
import random
import math
from player import Player
from enemy import Enemy
from boss import Boss
from obstacle import Obstacle
from upgrade import UpgradePair
from math_problem import MathProblem
from utils import create_heart_image, font_small, font_medium, font_large
from game_over import GameOverScreen
from zone_system import ZoneSystem
from notification_system import NotificationSystem
from achievement_system import AchievementSystem


class Game:
    def __init__(self, screen, problem_types):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.running = True
        self.score = 0
        self.level = 1
        self.player = Player()
        self.enemies = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.boss_bullets = pygame.sprite.Group()
        self.upgrade_pairs = []
        self.obstacles = pygame.sprite.Group()
        self.enemy_spawn_timer = 0
        self.obstacle_spawn_timer = 0
        self.problem_types = problem_types
        self.boss = None
        self.boss_spawn_score = 200
        self.boss_active = False
        
        # SYSTEM ACHIEVEMENTÓW
        self.achievement_system = AchievementSystem()
        self.achievement_system.reset_game_stats()

        # NOWE SYSTEMY
        self.zone_system = ZoneSystem()
        self.notification_system = NotificationSystem()
        self.boss_just_died = False
        self.zone_text_timer = 0
        self.zone_transition_cleanup_done = False

        # Dynamiczne tło
        self.background_stars = []
        self.background_nebulas = []
        self.background_planets = []
        self.background_offset = 0
        self.background_speed = 1
        self.init_background()

        self.screen_shake = 0
        self.screen_offset_x = 0
        self.screen_offset_y = 0

    def init_background(self):
        """Inicjalizuje dynamiczne tło"""
        # Gwiazdy
        for _ in range(200):
            self.background_stars.append(
                {
                    "x": random.randint(0, 800),
                    "y": random.randint(0, 1200),
                    "size": random.randint(1, 3),
                    "brightness": random.randint(150, 255),
                    "color_type": random.random(),
                }
            )

        # Mgławice
        for _ in range(6):
            self.background_nebulas.append(
                {
                    "x": random.randint(0, 800),
                    "y": random.randint(0, 1200),
                    "size": random.randint(80, 150),
                    "color": random.choice(
                        [(80, 30, 120), (30, 80, 120), (120, 30, 80), (80, 120, 30)]
                    ),
                }
            )

        # Planety
        for _ in range(4):
            self.background_planets.append(
                {
                    "x": random.randint(0, 800),
                    "y": random.randint(0, 1200),
                    "size": random.randint(25, 40),
                    "color": random.choice(
                        [
                            (200, 100, 50),
                            (50, 150, 200),
                            (150, 150, 100),
                            (200, 80, 100),
                        ]
                    ),
                    "has_rings": random.random() < 0.6,
                }
            )

    def draw_dynamic_background(self, surface, offset_y):
        """Rysuje dynamiczne tło z uwzględnieniem stref"""
        # UŻYJ KOLORU Z SYSTEMU STREF
        zone_color = self.zone_system.get_background_color()
        surface.fill(zone_color)

        # Gwiazdy
        for star in self.background_stars:
            y_pos = (star["y"] + offset_y) % 1200
            if 0 <= y_pos <= 600:  # Tylko gwiazdy w widocznym obszarze
                if star["color_type"] < 0.7:
                    color = (star["brightness"], star["brightness"], star["brightness"])
                elif star["color_type"] < 0.85:
                    color = (
                        star["brightness"] // 2,
                        star["brightness"] // 2,
                        star["brightness"],
                    )
                else:
                    color = (
                        star["brightness"],
                        star["brightness"] // 2,
                        star["brightness"] // 2,
                    )

                pygame.draw.circle(surface, color, (star["x"], y_pos), star["size"])

        # Mgławice
        for nebula in self.background_nebulas:
            y_pos = (nebula["y"] + offset_y) % 1200
            if -150 <= y_pos <= 750:  # Mgławice mogą być częściowo poza ekranem
                for i in range(nebula["size"], 0, -8):
                    alpha = 80 - (i * 80 // nebula["size"])
                    s = pygame.Surface((i * 2, i), pygame.SRCALPHA)
                    pygame.draw.ellipse(s, (*nebula["color"], alpha), (0, 0, i * 2, i))
                    surface.blit(s, (nebula["x"] - i, y_pos - i // 2))

        # Planety
        for planet in self.background_planets:
            y_pos = (planet["y"] + offset_y) % 1200
            if -40 <= y_pos <= 640:  # Planety mogą być częściowo poza ekranem
                pygame.draw.circle(
                    surface, planet["color"], (planet["x"], y_pos), planet["size"]
                )
                if planet["has_rings"]:
                    ring_color = random.choice(
                        [(180, 180, 150), (200, 200, 100), (150, 200, 200)]
                    )
                    pygame.draw.ellipse(
                        surface,
                        ring_color,
                        (
                            planet["x"] - planet["size"] * 1.8,
                            y_pos - planet["size"] // 3,
                            planet["size"] * 3.6,
                            planet["size"] * 0.6,
                        ),
                        2,
                    )

    def run(self):
        while self.running:
            current_time = pygame.time.get_ticks()
            self.handle_events(current_time)
            self.update(current_time)
            self.draw()
            self.clock.tick(60)

        # EKRAN KOŃCA GRY
        if self.player.health <= 0 and self.score > 0:
            game_over_screen = GameOverScreen(self.screen, self.score, self.achievement_system)
            player_name = game_over_screen.run()
            return self.score, player_name, self.achievement_system.get_earned_this_game()
        return self.score, None, []

    def handle_events(self, current_time):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

    def update(self, current_time):
        # Dynamiczne tło - przesuwanie
        self.background_offset = (self.background_offset + self.background_speed) % 1200

        # AKTUALIZUJ NOWE SYSTEMY
        self.zone_system.update()
        self.notification_system.update()

        # CZYŚĆ MAPĘ PODCZAS PRZEJŚCIA STREFY
        if self.zone_system.transition_active and not self.zone_transition_cleanup_done:
            if (
                self.zone_system.transition_timer > 30
            ):  # Poczekaj chwilę przed czyszczeniem
                self.clear_map_for_zone_transition()
                self.zone_transition_cleanup_done = True

        # RESETUJ FLAGĘ CZYSZCZENIA PO ZAKOŃCZENIU PRZEJŚCIA
        if not self.zone_system.transition_active and self.zone_transition_cleanup_done:
            self.zone_transition_cleanup_done = False

        self.player.update()
        self.player.shoot(self.bullets, current_time)
        self.bullets.update()
        self.enemies.update()
        self.boss_bullets.update()
        self.obstacles.update()

        # Sprawdź czy czas na bossa
        if not self.boss_active and self.score >= self.boss_spawn_score:
            self.spawn_boss()
            self.boss_spawn_score += 1000

        # Aktualizuj bossa jeśli jest aktywny
        if self.boss_active:
            self.boss.update(current_time, self.boss_bullets)
            if self.boss.health <= 0:
                self.score += 500
                self.boss_just_died = True
                # SPRAWDŹ PRZEJŚCIE STREFY
                if self.zone_system.check_zone_transition(self.boss_just_died):
                    self.notification_system.add_notification(
                        f"Nowa strefa: {self.zone_system.get_zone_name()}!",
                        (0, 255, 255),
                    )
                    self.zone_text_timer = 180
                self.boss_active = False
                self.boss = None
                print("Boss pokonany! +500 punktów")
        else:
            self.boss_just_died = False

        # Aktualizuj pary kulek
        for upgrade_pair in self.upgrade_pairs[:]:
            upgrade_pair.update()

            # Sprawdź kolizje z graczem
            collided_ball = None
            for ball in upgrade_pair.balls:
                if pygame.sprite.collide_mask(ball, self.player) and not ball.applied:
                    collided_ball = ball
                    break
            if collided_ball:
                collided_ball.applied = True
                if collided_ball.is_correct:
                    self.apply_upgrade(collided_ball.upgrade_type)
                else:
                    self.player.health -= 1
                upgrade_pair.remove()
                self.upgrade_pairs.remove(upgrade_pair)

        # Usuń tylko pary, których WSZYSTKIE kulki zniknęły z ekranu
        self.upgrade_pairs = [
            pair
            for pair in self.upgrade_pairs
            if any(ball.rect.bottom > 0 and ball.rect.top < 600 for ball in pair.balls)
        ]

        # Sprawdź kolizje z przeszkodami
        obstacle_hits = pygame.sprite.spritecollide(
            self.player, self.obstacles, True, pygame.sprite.collide_mask
        )
        for obstacle in obstacle_hits:
            self.player.health -= obstacle.damage
            print(f"Trafienie przeszkodą! -{obstacle.damage} zdrowia")

        # Sprawdź kolizje pocisków z przeszkodami
        bullet_obstacle_hits = pygame.sprite.groupcollide(
            self.bullets, self.obstacles, True, False, pygame.sprite.collide_mask
        )
        for bullet, hit_obstacles in bullet_obstacle_hits.items():
            for obstacle in hit_obstacles:
                obstacle.health -= bullet.damage
                if obstacle.health <= 0:
                    obstacle.kill()
                    self.score += 5

        # Sprawdź kolizje pocisków bossa z graczem
        boss_bullet_hits = pygame.sprite.spritecollide(
            self.player, self.boss_bullets, True, pygame.sprite.collide_mask
        )
        for bullet in boss_bullet_hits:
            self.player.health -= bullet.damage

        # Sprawdź kolizje pocisków gracza z bossem
        if self.boss_active:
            boss_hits = pygame.sprite.spritecollide(
                self.boss, self.bullets, True, pygame.sprite.collide_mask
            )
            for bullet in boss_hits:
                self.boss.health -= bullet.damage

        # Spawn przeciwników TYLKO jeśli nie ma aktywnego przejścia strefy
        if not self.zone_system.transition_active:
            self.enemy_spawn_timer += 1
            if self.enemy_spawn_timer >= 60:
                self.spawn_enemy()
                self.enemy_spawn_timer = 0

        # Sprawdź kolizje pocisków z wrogami
        self.check_collisions()

        if self.player.health <= 0:
            self.running = False

        # Spawn przeszkód TYLKO jeśli nie ma aktywnego przejścia strefy
        if not self.zone_system.transition_active:
            self.obstacle_spawn_timer += 1
            if self.obstacle_spawn_timer > 180:
                if random.random() < 0.3:
                    obstacle_type = "asteroid" if random.random() < 0.7 else "debris"
                    obstacle = Obstacle(obstacle_type)
                    self.obstacles.add(obstacle)
                self.obstacle_spawn_timer = 0
                
        # ŚLEDZENIE STATYSTYK DLA ACHIEVEMENTÓW
        #self.achievement_system.stats['enemies_killed'] = self.score // 10  # Przybliżona liczba
        #self.achievement_system.stats['shots_fired'] = self.player.shot_count * 100  # Przybliżone
        
        # Sprawdź achievementy
        self.achievement_system.check_achievements({}, self.notification_system)

    def clear_map_for_zone_transition(self):
        """Czyści całą mapę podczas przejścia strefy"""
        print("Czyszczenie mapy dla nowej strefy...")

        # Usuń wszystkich wrogów
        for enemy in self.enemies:
            enemy.kill()

        # Usuń wszystkie pociski
        for bullet in self.bullets:
            bullet.kill()

        for bullet in self.boss_bullets:
            bullet.kill()

        # Usuń wszystkie przeszkody
        for obstacle in self.obstacles:
            obstacle.kill()

        # Usuń wszystkie upgrady
        for upgrade_pair in self.upgrade_pairs[:]:
            upgrade_pair.remove()
            self.upgrade_pairs.remove(upgrade_pair)

        # Zresetuj timery spawnu
        self.enemy_spawn_timer = 0
        self.obstacle_spawn_timer = 0

        # Dodaj efekt wizualny
        self.screen_shake = 20
        self.notification_system.add_notification("Mapa wyczyszczona!", (255, 255, 0))

    def draw(self):
        # Rysuj dynamiczne tło
        self.draw_dynamic_background(self.screen, self.background_offset)

        # Zastosuj trzęsienie ekranu
        if self.screen_shake > 0:
            self.screen_shake -= 1
            self.screen_offset_x = random.randint(-5, 5)
            self.screen_offset_y = random.randint(-5, 5)
        else:
            self.screen_offset_x = 0
            self.screen_offset_y = 0

        # Rysuj wszystkie elementy z przesunięciem (TYLKO jeśli nie ma aktywnego przejścia)
        if (
            not self.zone_system.transition_active
            or self.zone_system.transition_timer > 60
        ):
            self.screen.blit(
                self.player.image,
                (
                    self.player.rect.x + self.screen_offset_x,
                    self.player.rect.y + self.screen_offset_y,
                ),
            )

            for bullet in self.bullets:
                self.screen.blit(
                    bullet.image,
                    (
                        bullet.rect.x + self.screen_offset_x,
                        bullet.rect.y + self.screen_offset_y,
                    ),
                )

            for bullet in self.boss_bullets:
                self.screen.blit(
                    bullet.image,
                    (
                        bullet.rect.x + self.screen_offset_x,
                        bullet.rect.y + self.screen_offset_y,
                    ),
                )

            for enemy in self.enemies:
                self.screen.blit(
                    enemy.image,
                    (
                        enemy.rect.x + self.screen_offset_x,
                        enemy.rect.y + self.screen_offset_y,
                    ),
                )

            for obstacle in self.obstacles:
                self.screen.blit(
                    obstacle.image,
                    (
                        obstacle.rect.x + self.screen_offset_x,
                        obstacle.rect.y + self.screen_offset_y,
                    ),
                )

        # Rysuj bossa jeśli jest aktywny
        if self.boss_active:
            self.screen.blit(
                self.boss.image,
                (
                    self.boss.rect.x + self.screen_offset_x,
                    self.boss.rect.y + self.screen_offset_y,
                ),
            )
            # Pasek zdrowia bossa
            health_width = 80
            health_percent = self.boss.health / self.boss.max_health
            pygame.draw.rect(
                self.screen,
                (255, 0, 0),
                (
                    self.boss.rect.x + self.screen_offset_x,
                    self.boss.rect.y - 10 + self.screen_offset_y,
                    health_width,
                    5,
                ),
            )
            pygame.draw.rect(
                self.screen,
                (0, 255, 0),
                (
                    self.boss.rect.x + self.screen_offset_x,
                    self.boss.rect.y - 10 + self.screen_offset_y,
                    health_width * health_percent,
                    5,
                ),
            )

        # Rysuj upgrady
        for upgrade_pair in self.upgrade_pairs:
            upgrade_pair.draw(self.screen, self.screen_offset_x, self.screen_offset_y)
            for ball in upgrade_pair.balls:
                self.screen.blit(
                    ball.image,
                    (
                        ball.rect.x + self.screen_offset_x,
                        ball.rect.y + self.screen_offset_y,
                    ),
                )

        # Rysuj nazwę strefy podczas przejścia
        if self.zone_text_timer > 0:
            self.zone_text_timer -= 1
            zone_text = font_large.render(
                self.zone_system.get_zone_name(), True, (255, 255, 255)
            )
            text_x = 400 - zone_text.get_width() // 2
            text_y = 200

            # Tło dla tekstu
            text_bg = pygame.Rect(
                text_x - 20,
                text_y - 10,
                zone_text.get_width() + 40,
                zone_text.get_height() + 20,
            )
            pygame.draw.rect(self.screen, (0, 0, 0, 180), text_bg)
            pygame.draw.rect(self.screen, (255, 255, 255), text_bg, 3)

            self.screen.blit(zone_text, (text_x, text_y))

        # RYSOWANIE POWIADOMIEŃ
        self.notification_system.draw(self.screen)

        # Rysuj HUD
        self.draw_hud()

        pygame.display.flip()

    def draw_hud(self):
        for i in range(self.player.health):
            heart = create_heart_image()
            self.screen.blit(heart, (10 + i * 35, 10))

        score_text = font_small.render(f"Punkty: {self.score}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 50))

        level_text = font_small.render(f"Poziom: {self.level}", True, (255, 255, 255))
        self.screen.blit(level_text, (10, 80))

        shot_text = font_small.render(
            f"Strzały: {self.player.shot_count}", True, (255, 255, 255)
        )
        self.screen.blit(shot_text, (10, 110))

        # Informacja o strefie
        zone_text = font_small.render(
            f"Strefa: {self.zone_system.get_zone_name()}", True, (200, 200, 255)
        )
        self.screen.blit(zone_text, (10, 140))

        # Informacja o bossie
        if self.boss_active:
            boss_text = font_small.render("BOSS!", True, (255, 0, 0))
            self.screen.blit(boss_text, (700, 10))

    def spawn_enemy(self):
        problem_type = random.choice(self.problem_types)
        enemy = Enemy(problem_type, self.level)
        self.enemies.add(enemy)

    def spawn_boss(self):
        self.boss = Boss(self.level, self.player)
        self.boss_active = True
        self.screen_shake = 90
        # RESETUJ DAMAGE NA BOSSA DLA ACHIEVEMENTU
        self.achievement_system.stats['current_boss_damage_taken'] = 0
        print(f"Boss pojawił się! Poziom: {self.level}, Zdrowie: {self.boss.health}")
        self.clear_enemies_and_bullets()

    def clear_enemies_and_bullets(self):
        for enemy in self.enemies:
            enemy.kill()
        for bullet in self.bullets:
            bullet.kill()
        for bullet in self.boss_bullets:
            bullet.kill()
        for upgrade_pair in self.upgrade_pairs[:]:
            upgrade_pair.remove()
            self.upgrade_pairs.remove(upgrade_pair)

    def check_collisions(self):
        hits = pygame.sprite.groupcollide(
            self.bullets, self.enemies, True, True, pygame.sprite.collide_mask
        )
        for bullet, hit_enemies in hits.items():
            for enemy in hit_enemies:
                self.score += 10
                
                # ŚLEDZENIE CELNOŚCI DLA ACHIEVEMENTU
                self.achievement_system.stats['shots_hit'] += 1
                
                # ŚLEDZENIE KILLI DLA ACHIEVEMENTU
                current_time = pygame.time.get_ticks()
                if current_time - self.achievement_system.stats['last_kill_time'] < 15000:  # 15 sekund
                    self.achievement_system.stats['kill_streak'] += 1
                else:
                    self.achievement_system.stats['kill_streak'] = 1
                    
                self.achievement_system.stats['last_kill_time'] = current_time
                self.achievement_system.stats['max_kill_streak'] = max(
                    self.achievement_system.stats['max_kill_streak'],
                    self.achievement_system.stats['kill_streak']
                )
                
                # ŚLEDZENIE LICZBY ZABITYCH PRZECIWNIKÓW DLA ACHIEVEMENTU
                self.achievement_system.stats['enemies_killed'] += 1
                
                # PROSTY EFEKT TRAFIENIA
                flash = pygame.Surface((50, 50), pygame.SRCALPHA)
                pygame.draw.circle(flash, (255, 255, 255, 150), (25, 25), 20)
                self.screen.blit(flash, (enemy.rect.x - 10, enemy.rect.y - 10))
                
                # SPAWN UPGRADE'ÓW
                if random.random() < 0.2:  # 20% szans na upgrade
                    self.spawn_upgrade_pair(enemy)

    def spawn_upgrade_pair(self, enemy):
        upgrade_pair = UpgradePair(enemy)
        self.upgrade_pairs.append(upgrade_pair)

    def apply_upgrade(self, upgrade_type):
        upgrade_types = ["health", "fire_rate", "damage", "speed", "multi_shot"]
        actual_upgrade = random.choice(upgrade_types)

        print(f"Zdobyto upgrade: {actual_upgrade}")

        # MAPOWANIE NA POLSKIE NAZWY
        upgrade_names = {
            "health": "++ Zdrowie ++",
            "fire_rate": "++ Szybkostrzelność ++",
            "damage": "++ Obrażenia ++",
            "speed": "++ Prędkość ++",
            "multi_shot": "++ Multi-strzały ++",
        }

        if actual_upgrade == "health":
            self.player.health = min(self.player.health + 1, 10)
        elif actual_upgrade == "fire_rate":
            self.player.fire_rate = max(self.player.fire_rate - 0.05, 0.05)
        elif actual_upgrade == "damage":
            self.player.damage += 1
        elif actual_upgrade == "speed":
            self.player.speed = min(self.player.speed + 1, 12)
        elif actual_upgrade == "multi_shot":
            if self.player.shot_count < 5:
                self.player.shot_count += 1
                self.player.shot_spread = 15

        # POWIADOMIENIE O UPGRADE'ACH
        if actual_upgrade in upgrade_names:
            self.notification_system.add_notification(
                upgrade_names[actual_upgrade], (0, 255, 0)
            )
            
        # ŚLEDZENIE UPGRADE'ÓW DLA ACHIEVEMENTU
        self.achievement_system.stats['upgrades_collected'] += 1
