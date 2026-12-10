# ==========================================
# LOADINGSCREEN.PY
# The first screen: the title, a small table where two mallets
# pass the puck back and forth, and a loading bar.
# After about 3 seconds it opens the menu.
# ==========================================

from OpenGL.GL import *
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18

from GameComponents.Drawing import draw_rect, draw_rect_outline, draw_text_centered, \
    draw_big_text_centered
from GameComponents.Mallet import Mallet, RADIUS as MALLET_RADIUS
from GameComponents.Puck import Puck, RADIUS as PUCK_RADIUS
from GameComponents.Table import draw_table, CENTER_X, CENTER_Y
from GameComponents.Language import text

LOADING_FRAMES = 180      # 180 frames / 60 fps = 3 seconds
PASS_FRAMES = 45          # frames for the puck to cross the table once
TABLE_SCALE = 0.6         # the table is drawn smaller here (Lab 5: glScalef)
AIM_Y = [260, 140, 380, 200, 330, 260]   # where each pass goes (up and down the table)


class LoadingScreen:

    def __init__(self, settings, table_texture):
        self.settings = settings
        self.table_texture = table_texture
        self.frame = 0
        self.mallet1 = Mallet(1, settings.player_color(1), settings.player_style(1))
        self.mallet2 = Mallet(2, settings.player_color(2), settings.player_style(2))
        self.puck = Puck()

    def handle_event(self, event):
        return None              # nothing to press while loading

    def update(self):
        self.frame += 1

        # Which pass are we in, and how far along it (0 -> 1)?
        number = self.frame // PASS_FRAMES
        part = (self.frame % PASS_FRAMES) / PASS_FRAMES
        going_right = number % 2 == 0
        start_y = AIM_Y[number % len(AIM_Y)]
        end_y = AIM_Y[(number + 1) % len(AIM_Y)]

        # Puck slides in a straight line from one mallet to the other
        left_x = self.mallet1.x + MALLET_RADIUS + PUCK_RADIUS
        right_x = self.mallet2.x - MALLET_RADIUS - PUCK_RADIUS
        if going_right:
            self.puck.x = left_x + (right_x - left_x) * part
        else:
            self.puck.x = right_x - (right_x - left_x) * part
        self.puck.trail = (self.puck.trail + [(self.puck.x, self.puck.y)])[-8:]
        self.puck.y = start_y + (end_y - start_y) * part
        self.puck.vx = 10        # only so the trail is drawn

        # The mallet that will receive the puck moves to meet it
        receiver = self.mallet2 if going_right else self.mallet1
        receiver.y += (end_y - receiver.y) * 0.12
        self.mallet1.update(None)          # keeps the star spinning
        self.mallet2.update(None)

        if self.frame >= LOADING_FRAMES:
            return "MENU"
        return None

    def draw(self):
        draw_rect(0, 0, 800, 600, (0.06, 0.06, 0.12))
        draw_big_text_centered(400, 480, text(self.settings, "title"), (0.3, 0.9, 1.0), 0.45, 5)

        # Draw the whole table scene smaller, in the middle of the screen
        glPushMatrix()
        glTranslatef(400, 300, 0)
        glScalef(TABLE_SCALE, TABLE_SCALE, 1)
        glTranslatef(-CENTER_X, -CENTER_Y, 0)
        draw_table(self.table_texture)
        self.mallet1.draw()
        self.mallet2.draw()
        self.puck.draw()
        glPopMatrix()

        # Loading bar fills up from left to right
        progress = min(1, self.frame / LOADING_FRAMES)
        draw_rect_outline(200, 110, 400, 24, (1, 1, 1))
        draw_rect(203, 113, 394 * progress, 18, (0.3, 0.9, 1.0))
        draw_text_centered(400, 80, text(self.settings, "loading") + f"  {int(progress * 100)}%",
                           (0.8, 0.8, 0.8), GLUT_BITMAP_HELVETICA_18)
