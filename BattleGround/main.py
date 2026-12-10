
# ==========================================
# MAIN.PY  -  BATTLE GROUND
# A 2-player tank battle made with Pygame + PyOpenGL.
#
# This file starts everything:
#   - opens the window and sets up OpenGL (2D for menus, 3D for the game)
#   - creates all the screens, the arena and the two tanks
#   - runs the main loop: read input -> update -> draw
#
# Screens: MENU, SETTINGS, HOW_TO_PLAY, MAP_SELECT, SKIN_SELECT, GAME
# Run with:  python main.py
#
# ==========================================
import pygame
import sys

from pygame.locals import DOUBLEBUF, OPENGL, QUIT
from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

from GameComponents.background import Background
from GameComponents.Buttons import ButtonManager
from GameComponents.SettingsPanel import SettingsPanel
from GameComponents.HowToPlayPanel import HowToPlayPanel
from GameComponents.MapSelectPanel import MapSelectPanel
from GameComponents.SkinSelectPanel import SkinSelectPanel
from GameComponents.Skins import load_skin_textures
from GameComponents.Arena import Arena
from GameComponents.Tank import Tank
from GameComponents.Title import Title
from GameComponents.Effects import Explosion
from GameComponents.HUD import HUD
from GameComponents.Audio import SoundEffects
from GameComponents.PowerUps import PowerUpManager


# ==========================================
# INITIALIZATION
# ==========================================

pygame.init()
glutInit(sys.argv)

WIDTH = 1280
HEIGHT = 720

# Ask for a depth buffer so 3D objects hide each other correctly (Lab 6)
pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)

pygame.display.set_mode(
    (WIDTH, HEIGHT),
    DOUBLEBUF | OPENGL
)

pygame.display.set_caption("BATTLE GROUND")


# ==========================================
# OPENGL INITIALIZATION
# ==========================================

glClearColor(0.05, 0.05, 0.05, 1.0)

glEnable(GL_BLEND)
glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)


# ==========================================
# 2D PROJECTION (MENU AND SETTINGS)
# ==========================================

def setup_2d_projection():

    glDisable(GL_DEPTH_TEST)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    glOrtho(
        0, WIDTH,
        0, HEIGHT,
        -1, 1
    )

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


# ==========================================
# 3D CAMERA (GAME ARENA)
# ==========================================

def setup_3d_camera():

    glEnable(GL_DEPTH_TEST)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    # Field of view 45, near plane 1 (better depth precision than 0.1)
    gluPerspective(
        45,
        WIDTH / HEIGHT,
        1,
        100
    )

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    # Camera high above the front wall, looking down at the arena
    # center (slightly toward the front so the whole arena is centered)
    gluLookAt(
        0, -13, 17.5,     # eye position
        0, -0.8, 0,       # point we look at
        0, 0, 1           # z axis is "up"
    )


# ==========================================
# LOAD GAME COMPONENTS
# ==========================================

background = Background(
    "Assets/backgrounds/Isometric Tank Battle Arena.png"
)

button_manager = ButtonManager()

# Big "BATTLE GROUND" title above the Start button
title = Title(WIDTH)

settings_panel = SettingsPanel(WIDTH, HEIGHT)

how_to_play_panel = HowToPlayPanel(WIDTH, HEIGHT)

map_select_panel = MapSelectPanel(WIDTH, HEIGHT)

arena = Arena()

# Tank skins: load the textures once, then the skin picker screen
# (created after the arena, because it uses the player colors)
skin_textures = load_skin_textures()

skin_select_panel = SkinSelectPanel(
    WIDTH, HEIGHT,
    skin_textures,
    arena.player1_color,
    arena.player2_color
)

# Two tanks on the spawn pads, facing each other
# Player 1: blue, left side, facing right (angle 0)
# Player 2: red, right side, facing left (angle 180)
player1 = Tank(
    arena.player1_spawn[0],
    arena.player1_spawn[1],
    0,
    arena.player1_color,
    {
        "forward": pygame.K_w,
        "backward": pygame.K_s,
        "left": pygame.K_a,
        "right": pygame.K_d,
        "shoot": pygame.K_SPACE
    }
)

player2 = Tank(
    arena.player2_spawn[0],
    arena.player2_spawn[1],
    180,
    arena.player2_color,
    {
        "forward": pygame.K_UP,
        "backward": pygame.K_DOWN,
        "left": pygame.K_LEFT,
        "right": pygame.K_RIGHT,
        "shoot": pygame.K_RETURN
    }
)

# All bullets that are flying right now
bullets = []

# Explosions that are playing right now
explosions = []

# Health bars, score and game-over panel
hud = HUD(WIDTH, HEIGHT)

# Sound effects (shot, hit, game over)
sounds = SoundEffects()

# Power-up tokens (health, double fire, shield, airstrike)
powerups = PowerUpManager()

# Rounds won by each player
scores = {1: 0, 2: 0}

# True when one tank has been destroyed; winner = 1 or 2
round_over = False
winner = None


# ==========================================
# START A NEW ROUND (scores are kept)
# ==========================================

def reset_round():

    global round_over, winner

    player1.reset()
    player2.reset()

    bullets.clear()
    explosions.clear()
    powerups.reset()

    round_over = False
    winner = None


# ==========================================
# END THE ROUND IF A TANK WAS DESTROYED
# Called after anything that can do damage (shells, rockets).
# ==========================================

def check_round_over():

    global round_over, winner

    if round_over:
        return

    for loser, winner_number in ((player1, 2), (player2, 1)):

        if loser.health == 0:

            round_over = True
            winner = winner_number
            scores[winner_number] += 1

            # "Game over" voice
            sounds.play_game_over()

            # Big explosion where the tank was
            explosions.append(
                Explosion(loser.x, loser.y, 0.5, (1.0, 0.55, 0.1), 3.0)
            )

            break


# ==========================================
# START A NEW MATCH (scores back to 0)
# ==========================================

def reset_match():

    scores[1] = 0
    scores[2] = 0

    reset_round()

current_screen = "MENU"


# ==========================================
# MAIN LOOP
# ==========================================

running = True
clock = pygame.time.Clock()

while running:

    # ======================================
    # HANDLE EVENTS
    # ======================================

    for event in pygame.event.get():

        if event.type == QUIT:
            running = False

        # ----------------------------------
        # MENU EVENTS
        # ----------------------------------

        if current_screen == "MENU":

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    mouse_x, mouse_y = event.pos
                    mouse_y = HEIGHT - mouse_y

                    clicked_button = button_manager.get_clicked_button(
                        mouse_x,
                        mouse_y
                    )

                    if clicked_button == "START":

                        # First choose a map
                        current_screen = "MAP_SELECT"

                    elif clicked_button == "HOW TO PLAY":

                        current_screen = "HOW_TO_PLAY"

                    elif clicked_button == "SETTINGS":

                        current_screen = "SETTINGS"

                    elif clicked_button == "EXIT":

                        running = False

        # ----------------------------------
        # SETTINGS EVENTS
        # ----------------------------------

        elif current_screen == "SETTINGS":

            result = settings_panel.handle_event(event)

            if result == "BACK":

                current_screen = "MENU"

        # ----------------------------------
        # MAP SELECT EVENTS
        # ----------------------------------

        elif current_screen == "MAP_SELECT":

            result = map_select_panel.handle_event(event)

            if result == "BACK":

                current_screen = "MENU"

            elif result in (1, 2, 3):

                # Build the chosen map, then let the players pick skins
                arena.load_map(result)

                current_screen = "SKIN_SELECT"

        # ----------------------------------
        # SKIN SELECT EVENTS
        # ----------------------------------

        elif current_screen == "SKIN_SELECT":

            result = skin_select_panel.handle_event(event)

            if result == "BACK":

                current_screen = "MAP_SELECT"

            elif result == "START":

                # Put the chosen skins on the two tanks
                player1.skin_texture = skin_select_panel.get_skin_texture(1)
                player2.skin_texture = skin_select_panel.get_skin_texture(2)

                # Menu music only: stop it when the battle starts
                pygame.mixer.music.stop()

                # Fresh match every time a battle starts
                reset_match()

                current_screen = "GAME"

        # ----------------------------------
        # HOW TO PLAY EVENTS
        # ----------------------------------

        elif current_screen == "HOW_TO_PLAY":

            result = how_to_play_panel.handle_event(event)

            if result == "BACK":

                current_screen = "MENU"

        # ----------------------------------
        # GAME EVENTS
        # ----------------------------------

        elif current_screen == "GAME":

            # ESC goes back to the main menu and restarts the menu music
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    settings_panel.play_song(settings_panel.selected_song)

                    current_screen = "MENU"

                # R starts a new round after the game is over
                if event.key == pygame.K_r and round_over:

                    reset_round()


    # ======================================
    # CLEAR SCREEN
    # ======================================

    glClear(
        GL_COLOR_BUFFER_BIT |
        GL_DEPTH_BUFFER_BIT
    )


    # ======================================
    # DRAW MAIN MENU
    # ======================================

    if current_screen == "MENU":

        setup_2d_projection()

        # Draw background
        background.draw(WIDTH, HEIGHT)

        # Draw the game title
        title.draw()

        # Get mouse position
        mouse_x, mouse_y = pygame.mouse.get_pos()
        mouse_y = HEIGHT - mouse_y

        # Draw menu buttons
        button_manager.draw(mouse_x, mouse_y)


    # ======================================
    # DRAW SETTINGS PANEL
    # ======================================

    elif current_screen == "SETTINGS":

        setup_2d_projection()

        # Menu background behind the panel
        background.draw(WIDTH, HEIGHT)

        settings_panel.draw()


    # ======================================
    # DRAW MAP SELECTION
    # ======================================

    elif current_screen == "MAP_SELECT":

        setup_2d_projection()

        background.draw(WIDTH, HEIGHT)

        map_select_panel.draw()


    # ======================================
    # DRAW SKIN SELECTION
    # ======================================

    elif current_screen == "SKIN_SELECT":

        setup_2d_projection()

        background.draw(WIDTH, HEIGHT)

        skin_select_panel.draw()


    # ======================================
    # DRAW HOW TO PLAY PANEL
    # ======================================

    elif current_screen == "HOW_TO_PLAY":

        setup_2d_projection()

        background.draw(WIDTH, HEIGHT)

        how_to_play_panel.draw()


    # ======================================
    # DRAW 3D GAME ARENA
    # ======================================

    elif current_screen == "GAME":

        setup_3d_camera()

        # Read which keys are held down and move both tanks
        keys = pygame.key.get_pressed()

        # Tanks can only move and shoot while the round is running
        if not round_over:

            player1.update(keys, arena, player2)
            player2.update(keys, arena, player1)

            # Shooting: each tank may add a new bullet to the list
            for player in (player1, player2):

                new_bullet = player.try_shoot(keys)

                if new_bullet is not None:
                    bullets.append(new_bullet)
                    sounds.play_shot()

        # Move every bullet and check what it hits.
        # A bullet that hit something makes an explosion.
        for bullet in bullets:

            # Once the round is over, shells can no longer damage tanks
            # (so two shells hitting in the same frame cannot kill both)
            if round_over:
                targets = []
            else:
                targets = [player1, player2]

            bullet.update(arena, targets)

            # Did this shell just destroy a tank? Then the round is over.
            check_round_over()

            if not bullet.alive:

                if bullet.hit_tank:
                    size = 1.6       # bigger boom when a tank is hit
                    sounds.play_hit()
                else:
                    size = 1.0

                explosions.append(
                    Explosion(bullet.x, bullet.y, bullet.z, bullet.glow_color, size)
                )

        bullets = [bullet for bullet in bullets if bullet.alive]

        # Power-ups: spawn tokens, pickups, falling rockets
        powerups.update(arena, player1, player2, not round_over, explosions, sounds)

        # A rocket may have destroyed a tank
        check_round_over()

        # Age the explosions and remove finished ones
        for explosion in explosions:
            explosion.update()

        explosions = [explosion for explosion in explosions if explosion.alive]

        arena.draw()

        player1.draw()
        player2.draw()

        powerups.draw()

        for bullet in bullets:
            bullet.draw()

        # Explosions last, because they are transparent
        for explosion in explosions:
            explosion.draw()

        # 2D interface on top of the 3D scene
        setup_2d_projection()

        hud.draw(player1, player2, scores)

        if round_over:
            hud.draw_game_over(winner, scores)


    # ======================================
    # UPDATE DISPLAY
    # ======================================

    pygame.display.flip()

    clock.tick(60)


# ==========================================
# CLOSE GAME
# ==========================================

pygame.quit()
sys.exit()
