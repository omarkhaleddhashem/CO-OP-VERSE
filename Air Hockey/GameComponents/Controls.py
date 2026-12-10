# ==========================================
# CONTROLS.PY
# Which keyboard key does what, for each player.
# The Mallet class only reads these dictionaries, so changing
# a key here changes it everywhere (also in "How to Play").
# ==========================================

import pygame

PLAYER1_KEYS = {
    "up":    pygame.K_w,
    "down":  pygame.K_s,
    "left":  pygame.K_a,
    "right": pygame.K_d,
}

PLAYER2_KEYS = {
    "up":    pygame.K_UP,
    "down":  pygame.K_DOWN,
    "left":  pygame.K_LEFT,
    "right": pygame.K_RIGHT,
}

# The names shown on the How to Play screen
PLAYER1_KEY_NAMES = {"up": "W", "down": "S", "left": "A", "right": "D"}
PLAYER2_KEY_NAMES = {"up": "UP", "down": "DOWN", "left": "LEFT", "right": "RIGHT"}
