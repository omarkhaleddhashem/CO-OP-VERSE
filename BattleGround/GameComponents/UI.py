
# ==========================================
# UI.PY
# One shared style for every menu screen, so the home screen,
# Settings and How to Play all look like the in-game panels:
#   dark see-through panels, orange borders, military font.
#
# UIDrawer has the small drawing tools every screen needs:
#   draw_rectangle, draw_outline, draw_panel, draw_button,
#   draw_text, point_inside
# Everything is OpenGL (quads, polygons, lines, textures).
#
# ==========================================

import pygame
from OpenGL.GL import *
from pathlib import Path


# Shared colors (0-1 for OpenGL, 0-255 for pygame text)
PANEL_COLOR = (0.08, 0.09, 0.11)
ORANGE = (1.0, 0.45, 0.10)
ORANGE_DARK = (0.80, 0.28, 0.04)
LIGHT_ORANGE = (1.0, 0.80, 0.40)

TEXT_WHITE = (255, 255, 255)
TEXT_ORANGE = (255, 170, 60)
TEXT_GREY = (180, 180, 180)
TEXT_BLUE = (90, 150, 255)
TEXT_RED = (255, 90, 70)


class UIDrawer:

    def __init__(self):

        project_folder = Path(__file__).resolve().parent.parent
        self.font_path = project_folder / "Assets" / "fonts" / "BlackOpsOne-Regular.ttf"

        self.fonts = {}       # size -> pygame font
        self.textures = {}    # (text, size, color) -> (texture, width, height)


    # ======================================
    # FONT OF A GIVEN SIZE (Arial if the font file is missing)
    # ======================================

    def get_font(self, size):

        if size not in self.fonts:

            if self.font_path.exists():
                self.fonts[size] = pygame.font.Font(str(self.font_path), size)
            else:
                self.fonts[size] = pygame.font.SysFont("Arial", size, bold=True)

        return self.fonts[size]


    # ======================================
    # FILLED RECTANGLE (alpha = transparency)
    # ======================================

    def draw_rectangle(self, x, y, width, height, color, alpha=1.0):

        glColor4f(color[0], color[1], color[2], alpha)

        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()


    # ======================================
    # RECTANGLE OUTLINE
    # ======================================

    def draw_outline(self, x, y, width, height, color, line_width=2):

        glLineWidth(line_width)
        glColor3f(*color)

        glBegin(GL_LINE_LOOP)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()

        glLineWidth(1)


    # ======================================
    # PANEL: darkened screen + dark box + colored border
    # (the same look as the game-over panel)
    # ======================================

    def draw_panel(self, x, y, width, height, border=ORANGE, darken=True):

        if darken:
            self.draw_rectangle(0, 0, 1280, 720, (0, 0, 0), 0.55)

        self.draw_rectangle(x, y, width, height, PANEL_COLOR, 0.92)
        self.draw_outline(x, y, width, height, border, 4)


    # ======================================
    # BUTTON
    # A box with two cut corners (military style).
    # hovered  -> filled orange with a soft glow
    # selected -> filled orange (used for the chosen song)
    # ======================================

    def chamfer_points(self, x, y, width, height, cut):

        # 6 corners: bottom-left and top-right corners are cut off
        return [
            (x + cut, y),
            (x + width, y),
            (x + width, y + height - cut),
            (x + width - cut, y + height),
            (x, y + height),
            (x, y + cut)
        ]

    def draw_button(self, x, y, width, height, label, hovered=False,
                    selected=False, text_size=26):

        cut = min(16, height / 3)
        points = self.chamfer_points(x, y, width, height, cut)

        # Soft glow behind a hovered button (a bigger, see-through copy)
        if hovered:
            glow = self.chamfer_points(x - 6, y - 6, width + 12, height + 12, cut + 4)
            glColor4f(ORANGE[0], ORANGE[1], ORANGE[2], 0.30)
            glBegin(GL_POLYGON)
            for px, py in glow:
                glVertex2f(px, py)
            glEnd()

        # Fill: orange gradient when active, dark when not.
        # Each corner gets a color; OpenGL blends them across the button.
        glBegin(GL_POLYGON)

        for px, py in points:

            if hovered or selected:
                if py > y + height / 2:
                    glColor4f(*ORANGE, 1.0)          # top half brighter
                else:
                    glColor4f(*ORANGE_DARK, 1.0)     # bottom half darker
            else:
                glColor4f(*PANEL_COLOR, 0.88)

            glVertex2f(px, py)

        glEnd()

        # Border
        if hovered:
            border = LIGHT_ORANGE
        else:
            border = ORANGE

        glLineWidth(3)
        glColor3f(*border)
        glBegin(GL_LINE_LOOP)
        for px, py in points:
            glVertex2f(px, py)
        glEnd()
        glLineWidth(1)

        # Small orange stripe on the left side (only when not active,
        # and only on wide buttons so it does not cover the label)
        if not (hovered or selected) and width >= 120:
            self.draw_rectangle(x + 10, y + height * 0.3, 5, height * 0.4, ORANGE)

        # Label in the middle
        self.draw_text(label, x + width / 2, y + height / 2, text_size,
                       TEXT_WHITE, align="center", valign="center")


    # ======================================
    # TEXT (pygame makes the image once, OpenGL draws it as a texture)
    # align:  "left", "center" or "right"  (horizontal position of x)
    # valign: "bottom" or "center"          (vertical position of y)
    # ======================================

    def draw_text(self, text, x, y, size, color=TEXT_WHITE,
                  align="left", valign="bottom"):

        key = (text, size, color)

        if key not in self.textures:

            surface = self.get_font(size).render(text, True, color)
            data = pygame.image.tostring(surface, "RGBA", True)

            texture = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

            glTexImage2D(
                GL_TEXTURE_2D, 0, GL_RGBA,
                surface.get_width(), surface.get_height(), 0,
                GL_RGBA, GL_UNSIGNED_BYTE, data
            )

            self.textures[key] = (texture, surface.get_width(), surface.get_height())

        texture, w, h = self.textures[key]

        if align == "center":
            x = x - w / 2
        elif align == "right":
            x = x - w

        if valign == "center":
            y = y - h / 2

        glEnable(GL_TEXTURE_2D)
        glColor4f(1, 1, 1, 1)
        glBindTexture(GL_TEXTURE_2D, texture)

        glBegin(GL_QUADS)
        glTexCoord2f(0, 0)
        glVertex2f(x, y)
        glTexCoord2f(1, 0)
        glVertex2f(x + w, y)
        glTexCoord2f(1, 1)
        glVertex2f(x + w, y + h)
        glTexCoord2f(0, 1)
        glVertex2f(x, y + h)
        glEnd()

        glDisable(GL_TEXTURE_2D)


    # ======================================
    # IS A POINT INSIDE A RECTANGLE (x, y, width, height)?
    # ======================================

    def point_inside(self, px, py, rectangle):

        x, y, width, height = rectangle

        return x <= px <= x + width and y <= py <= y + height
