
# ==========================================
# BUTTONS.PY
# The four main menu buttons: START, HOW TO PLAY, SETTINGS, EXIT.
#
# They are drawn with OpenGL in the shared UI style (UI.py):
# dark box with cut corners and an orange border; when the mouse
# is over a button it lights up orange and glows.
#
# ==========================================

from OpenGL.GL import *

from GameComponents.UI import UIDrawer


# ==========================================
# BUTTON SETTINGS
# ==========================================

BUTTON_WIDTH = 380
BUTTON_HEIGHT = 66

BUTTON_X = (1280 - BUTTON_WIDTH) / 2     # centered on the screen

# Bottom edge (y) of each button, top to bottom
BUTTONS = {
    "START": 410,
    "HOW TO PLAY": 325,
    "SETTINGS": 240,
    "EXIT": 155,
}


# ==========================================
# BUTTON MANAGER CLASS
# ==========================================

class ButtonManager:

    def __init__(self):

        self.ui = UIDrawer()


    # ======================================
    # DRAW ALL BUTTONS
    # mouse_x, mouse_y: mouse position (y measured from the bottom)
    # ======================================

    def draw(self, mouse_x, mouse_y):

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        for name, y in BUTTONS.items():

            rectangle = (BUTTON_X, y, BUTTON_WIDTH, BUTTON_HEIGHT)
            hovering = self.ui.point_inside(mouse_x, mouse_y, rectangle)

            self.ui.draw_button(
                BUTTON_X, y,
                BUTTON_WIDTH, BUTTON_HEIGHT,
                name,
                hovered=hovering,
                text_size=28
            )

        glDisable(GL_BLEND)


    # ======================================
    # DETECT BUTTON CLICK
    # Returns the button name, or None if no button was clicked
    # ======================================

    def get_clicked_button(self, mouse_x, mouse_y):

        for name, y in BUTTONS.items():

            rectangle = (BUTTON_X, y, BUTTON_WIDTH, BUTTON_HEIGHT)

            if self.ui.point_inside(mouse_x, mouse_y, rectangle):
                return name

        return None
