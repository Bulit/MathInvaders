import pygame
from utils import font_medium

class NotificationSystem:
    def __init__(self):
        self.notifications = []
        self.duration = 120  # 2 sekundy

    def add_notification(self, message, color=(0, 255, 0)):
        """Dodaje nowe powiadomienie"""
        self.notifications.append({
            'text': message,
            'color': color,
            'timer': self.duration
        })

    def update(self):
        """Aktualizuje timery powiadomień"""
        for notification in self.notifications[:]:
            notification['timer'] -= 1
            if notification['timer'] <= 0:
                self.notifications.remove(notification)

    def draw(self, surface):
        """Rysuje powiadomienia na ekranie"""
        y_offset = 150
        for notification in self.notifications:
            # Tekst powiadomienia
            text_surface = font_medium.render(notification['text'], True, notification['color'])
            
            # Przezroczyste tło
            bg_rect = pygame.Rect(
                400 - text_surface.get_width()//2 - 10, 
                y_offset - 5, 
                text_surface.get_width() + 20, 
                text_surface.get_height() + 10
            )
            
            bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            bg_surface.fill((0, 0, 0, 150))  # Czarne tło z przezroczystością
            surface.blit(bg_surface, bg_rect)
            
            # Obramowanie
            pygame.draw.rect(surface, notification['color'], bg_rect, 2)
            
            # Tekst
            surface.blit(text_surface, (400 - text_surface.get_width()//2, y_offset))
            y_offset += 40