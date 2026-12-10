# ==========================================
# CONTROLS.PY
# Which keyboard key does what, for each player.
# The Stickman class only reads these dictionaries, so changing
# a key here changes it everywhere (also in "How to Play").
# ==========================================

import pygame

PLAYER1_KEYS = {
    "left":  pygame.K_a,
    "right": pygame.K_d,
    "jump":  pygame.K_w,
    "block": pygame.K_s,
    "punch": pygame.K_f,
    "kick":  pygame.K_g,
}

PLAYER2_KEYS = {
    "left":  pygame.K_LEFT,
    "right": pygame.K_RIGHT,
    "jump":  pygame.K_UP,
    "block": pygame.K_DOWN,
    "punch": pygame.K_RETURN,     # Enter
    "kick":  pygame.K_RSHIFT,     # Right Shift
}

# The names shown on the How to Play screen
PLAYER1_KEY_NAMES = {"left": "A", "right": "D", "jump": "W", "block": "S", "punch": "F", "kick": "G"}
PLAYER2_KEY_NAMES = {"left": "LEFT", "right": "RIGHT", "jump": "UP", "block": "DOWN",
                     "punch": "ENTER", "kick": "RIGHT SHIFT"}
