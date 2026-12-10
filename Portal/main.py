"""
GAME PORTAL - one place to start all the games.

Install:  pip install pygame PyOpenGL
Run:      python main.py      (from inside the Portal folder)

The Portal folder sits next to the game folders:
    12th Project/
        Portal/            <- this program
        Air Hockey/
        Stickman Fight/
        BattleGround/
        Chicken Invaders/
        Fireboy_VS_WaterGirl/
Each game is started as its own process (with its own venv if it has one).
"""
import pygame

from constants import RATE


def main():
    pygame.mixer.pre_init(RATE, -16, 1, 512)
    pygame.init()
    from app import App           # imported after pygame is initialised
    App().run()
    pygame.quit()


if __name__ == "__main__":
    main()
