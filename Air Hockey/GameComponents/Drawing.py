# ==========================================
# DRAWING.PY
# Small helper functions that every screen uses to draw with OpenGL.
#
# The window uses pixel coordinates (see main.py):
#   (0, 0) is the bottom-left corner, (800, 600) is the top-right corner.
#
# Ideas from the labs:
#   Lab 2  - glBegin / glVertex2f to draw shapes
#   Lab 7  - load_texture + textured quad, and text with GLUT
# ==========================================

import math
import pygame
from OpenGL.GL import *
from OpenGL.GLUT import *


# ------------------------------------------
# SHAPES
# ------------------------------------------

def draw_rect(x, y, w, h, color, alpha=1.0):
    # Filled rectangle. (x, y) = bottom-left corner. alpha < 1 = see-through.
    glColor4f(color[0], color[1], color[2], alpha)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()


def draw_rect_outline(x, y, w, h, color, width=2):
    glColor3f(*color)
    glLineWidth(width)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()


def draw_circle(cx, cy, radius, color, filled=True, segments=32, alpha=1.0):
    # A circle is a polygon with many corners. We find each corner
    # with cos / sin around the centre. alpha < 1 makes it see-through.
    glColor4f(color[0], color[1], color[2], alpha)
    glBegin(GL_TRIANGLE_FAN if filled else GL_LINE_LOOP)
    for i in range(segments):
        angle = 2 * math.pi * i / segments
        glVertex2f(cx + math.cos(angle) * radius, cy + math.sin(angle) * radius)
    glEnd()


def draw_arc(cx, cy, radius, start_deg, end_deg, color, width=3, segments=24):
    # Part of a circle outline, from start_deg to end_deg (0 = right, 90 = up)
    glColor3f(*color)
    glLineWidth(width)
    glBegin(GL_LINE_STRIP)
    for i in range(segments + 1):
        angle = math.radians(start_deg + (end_deg - start_deg) * i / segments)
        glVertex2f(cx + math.cos(angle) * radius, cy + math.sin(angle) * radius)
    glEnd()


def draw_line(x1, y1, x2, y2, color, width=4):
    glColor3f(*color)
    glLineWidth(width)
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()


# ------------------------------------------
# TEXTURES (Lab 7)
# ------------------------------------------

def load_texture(filename):
    surface = pygame.image.load(filename)
    data = pygame.image.tobytes(surface, "RGBA", True)   # True = flip for OpenGL
    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, surface.get_width(), surface.get_height(),
                 0, GL_RGBA, GL_UNSIGNED_BYTE, data)
    return tex_id


def draw_textured_rect(tex_id, x, y, w, h, brightness=1.0):
    # brightness < 1 darkens the picture (used behind the menus)
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glColor3f(brightness, brightness, brightness)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + w, y)
    glTexCoord2f(1, 1); glVertex2f(x + w, y + h)
    glTexCoord2f(0, 1); glVertex2f(x, y + h)
    glEnd()
    glDisable(GL_TEXTURE_2D)


# ------------------------------------------
# TEXT (Lab 7: glutBitmapCharacter)
# ------------------------------------------

def draw_text(x, y, text, color=(1, 1, 1), font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(*color)
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))


def draw_text_centered(cx, y, text, color=(1, 1, 1), font=GLUT_BITMAP_HELVETICA_18):
    # Measure the text width, then start half of it to the left
    width = sum(glutBitmapWidth(font, ord(ch)) for ch in text)
    draw_text(cx - width / 2, y, text, color, font)


def draw_text_right(right_x, y, text, color=(1, 1, 1), font=GLUT_BITMAP_HELVETICA_18):
    # Text that ENDS at right_x (used for player 2 on the right side)
    width = sum(glutBitmapWidth(font, ord(ch)) for ch in text)
    draw_text(right_x - width, y, text, color, font)


def draw_big_text_centered(cx, y, text, color, size=0.35, width=4):
    # Big titles use GLUT's "stroke" font: letters made of lines,
    # so we can make them any size with glScalef (Lab 5).
    text_width = sum(glutStrokeWidth(GLUT_STROKE_ROMAN, ord(ch)) for ch in text)
    glColor3f(*color)
    glLineWidth(width)
    glPushMatrix()
    glTranslatef(cx - text_width * size / 2, y, 0)
    glScalef(size, size, 1)
    for ch in text:
        glutStrokeCharacter(GLUT_STROKE_ROMAN, ord(ch))
    glPopMatrix()
