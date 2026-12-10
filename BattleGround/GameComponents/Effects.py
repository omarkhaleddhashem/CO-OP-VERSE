
# ==========================================
# EFFECTS.PY
# Visual effects that only live for a short time.
#
# Explosion: a glowing disc that grows and fades out.
# It is drawn with GL_TRIANGLE_FAN: the center vertex is bright and
# solid, the outer ring is transparent, and OpenGL blends the colors
# between them (a "radial gradient").
#
# ==========================================

import math
from OpenGL.GL import *


class Explosion:

    def __init__(self, x, y, z, color, size=1.0):

        self.x = x
        self.y = y
        self.z = z
        self.color = color

        self.max_radius = 0.6 * size
        self.life = 18            # total frames the effect lasts
        self.age = 0              # frames since it started
        self.alive = True


    # ======================================
    # AGE THE EXPLOSION BY ONE FRAME
    # ======================================

    def update(self):

        self.age += 1

        if self.age >= self.life:
            self.alive = False


    # ======================================
    # DRAW THE EXPLOSION
    # ======================================

    def draw(self):

        # progress goes from 0 (just started) to 1 (finished)
        progress = self.age / self.life

        radius = self.max_radius * (0.3 + 0.7 * progress)   # grows
        alpha = 1.0 - progress                              # fades

        r, g, b = self.color

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        # Do not write to the depth buffer, so the transparent
        # edges do not hide things behind them
        glDepthMask(GL_FALSE)

        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)

        glBegin(GL_TRIANGLE_FAN)

        # Center: white-hot and solid
        glColor4f(1.0, 1.0, 1.0, alpha)
        glVertex3f(0, 0, 0)

        # Outer ring: tank color, fully transparent
        for i in range(17):
            angle = 2 * math.pi * i / 16
            glColor4f(r, g, b, 0.0)
            glVertex3f(radius * math.cos(angle), radius * math.sin(angle), 0)

        glEnd()

        # A bright ring that expands (the shock wave)
        glLineWidth(2)
        glColor4f(r, g, b, alpha)

        glBegin(GL_LINE_LOOP)
        for i in range(16):
            angle = 2 * math.pi * i / 16
            glVertex3f(radius * math.cos(angle), radius * math.sin(angle), 0)
        glEnd()

        glLineWidth(1)

        glPopMatrix()

        glDepthMask(GL_TRUE)
        glDisable(GL_BLEND)


# ==========================================
# SHIELD BUBBLE
# A see-through dome around a tank, made of quads like the
# low-poly ball (slices x stacks), plus two glowing rings.
# "timer" makes it pulse a little.
# ==========================================

def draw_shield_bubble(x, y, radius, timer):

    pulse = 1.0 + 0.04 * math.sin(timer * 0.3)
    r = radius * pulse

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glDepthMask(GL_FALSE)

    glPushMatrix()
    glTranslatef(x, y, 0)

    slices = 16
    stacks = 6

    # Dome: only the upper half of a ball (latitude 0 to 90 degrees)
    glBegin(GL_QUADS)

    for i in range(stacks):

        lat1 = (math.pi / 2) * i / stacks
        lat2 = (math.pi / 2) * (i + 1) / stacks

        for j in range(slices):

            lon1 = 2 * math.pi * j / slices
            lon2 = 2 * math.pi * (j + 1) / slices

            # More see-through at the top, stronger at the edge
            glColor4f(0.3, 0.85, 1.0, 0.30 - 0.2 * i / stacks)

            for lat, lon in ((lat1, lon1), (lat1, lon2), (lat2, lon2), (lat2, lon1)):
                glVertex3f(r * math.cos(lat) * math.cos(lon),
                           r * math.cos(lat) * math.sin(lon),
                           r * math.sin(lat))

    glEnd()

    # Two bright rings: one on the floor, one half way up
    glLineWidth(2)
    glColor4f(0.5, 0.95, 1.0, 0.9)

    for lat in (0.05, 0.6):
        glBegin(GL_LINE_LOOP)
        for j in range(slices * 2):
            lon = 2 * math.pi * j / (slices * 2)
            glVertex3f(r * math.cos(lat) * math.cos(lon),
                       r * math.cos(lat) * math.sin(lon),
                       r * math.sin(lat))
        glEnd()

    glLineWidth(1)

    glPopMatrix()

    glDepthMask(GL_TRUE)
    glDisable(GL_BLEND)
