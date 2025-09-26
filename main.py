import pygame
from game import Game
from menu import MainMenu


def main():
    pygame.init()
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Math Invaders")

    menu = MainMenu(screen)
    menu.run()

    pygame.quit()


if __name__ == "__main__":
    main()
