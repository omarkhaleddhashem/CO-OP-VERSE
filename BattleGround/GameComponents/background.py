
# ==========================================
# BACKGROUND.PY
# The picture behind all the menu screens.
#
# Pillow opens the image, we upload it as an OpenGL texture once,
# and every frame we draw it on one quad that fills the window.
#
# ==========================================

from OpenGL.GL import *
from PIL import Image


class Background:

    def __init__(self, image_path):

        # Load the background image
        image = Image.open(image_path).convert("RGB")

        # Flip image vertically for OpenGL
        image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

        self.width = image.width
        self.height = image.height

        # Create OpenGL texture
        self.texture = glGenTextures(1)

        glBindTexture(GL_TEXTURE_2D, self.texture)

        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        glTexImage2D(GL_TEXTURE_2D,0,GL_RGB,self.width,self.height,0,GL_RGB,GL_UNSIGNED_BYTE,image.tobytes())

    def draw(self, screen_width, screen_height):

        glEnable(GL_TEXTURE_2D)

        glBindTexture(GL_TEXTURE_2D, self.texture)

        glColor3f(1, 1, 1)

        glBegin(GL_QUADS)

        glTexCoord2f(0, 0)
        glVertex2f(0, 0)

        glTexCoord2f(1, 0)
        glVertex2f(screen_width, 0)

        glTexCoord2f(1, 1)
        glVertex2f(screen_width, screen_height)

        glTexCoord2f(0, 1)
        glVertex2f(0, screen_height)

        glEnd()

        glDisable(GL_TEXTURE_2D)
