
# ==========================================
# TITLE.PY
# The big "BATTLE GROUND" title on the main menu.
#
# The title is a PNG image (Assets/title/battleground_title.png).
# We load it as an OpenGL texture (like the menu background)
# and draw it on a textured quad above the Start button.
#
# ==========================================

import pygame
from OpenGL.GL import *
from pathlib import Path


class Title:

    def __init__(self, screen_width=1280, center_y=600, width=820):

        project_folder = Path(__file__).resolve().parent.parent
        image_path = project_folder / "Assets" / "title" / "battleground_title.png"

        # Where and how big to draw the title (in pixels)
        self.center_x = screen_width / 2
        self.center_y = center_y
        self.width = width

        # Load the image and keep its shape (height follows the width)
        self.texture, image_width, image_height = self.load_texture(image_path)
        self.height = width * image_height / image_width


    # ======================================
    # LOAD PNG AS OPENGL TEXTURE
    # ======================================

    def load_texture(self, image_path):

        image = pygame.image.load(str(image_path)).convert_alpha()

        width, height = image.get_size()

        # True = flip the image, because OpenGL starts at the bottom
        image_data = pygame.image.tostring(image, "RGBA", True)

        texture = glGenTextures(1)

        glBindTexture(GL_TEXTURE_2D, texture)

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP)

        glTexImage2D(
            GL_TEXTURE_2D, 0, GL_RGBA,
            width, height, 0,
            GL_RGBA, GL_UNSIGNED_BYTE,
            image_data
        )

        return texture, width, height


    # ======================================
    # DRAW THE TITLE
    # ======================================

    def draw(self):

        # Half size of the title (it stays still, no animation)
        half_w = self.width / 2
        half_h = self.height / 2

        x1 = self.center_x - half_w
        x2 = self.center_x + half_w
        y1 = self.center_y - half_h
        y2 = self.center_y + half_h

        glEnable(GL_TEXTURE_2D)

        # Transparency, so only the letters show (not a box)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glColor4f(1, 1, 1, 1)
        glBindTexture(GL_TEXTURE_2D, self.texture)

        glBegin(GL_QUADS)

        glTexCoord2f(0, 0)
        glVertex2f(x1, y1)

        glTexCoord2f(1, 0)
        glVertex2f(x2, y1)

        glTexCoord2f(1, 1)
        glVertex2f(x2, y2)

        glTexCoord2f(0, 1)
        glVertex2f(x1, y2)

        glEnd()

        glDisable(GL_BLEND)
        glDisable(GL_TEXTURE_2D)
