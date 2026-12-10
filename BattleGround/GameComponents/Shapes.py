
# ==========================================
# SHAPES.PY
# Small drawing helpers shared by the arena and the obstacles.
#
# We do NOT use OpenGL lighting (it is not in our labs).
# Instead we fake light by giving every face its own brightness:
#   top faces are brightest, faces turned away from the light are darker.
# This makes plain colored boxes look 3D.
#
# ==========================================

import math
from OpenGL.GL import *


# Brightness of each side of a box (1.0 = full color)
TOP_LIGHT = 1.00
FRONT_LIGHT = 0.80    # side facing the camera (-y)
LEFT_LIGHT = 0.70     # side facing -x
RIGHT_LIGHT = 0.55    # side facing +x
BACK_LIGHT = 0.60     # side facing +y
BOTTOM_LIGHT = 0.40

# Direction the "sun" comes from (used for the round shapes)
LIGHT_DIRECTION = (-0.40, -0.50, 0.77)


# ======================================
# MAKE A COLOR DARKER OR BRIGHTER
# ======================================

def shade(color, brightness):

    r, g, b = color

    return (
        min(1.0, r * brightness),
        min(1.0, g * brightness),
        min(1.0, b * brightness)
    )


# ======================================
# DRAW A SHADED BOX
# (x, y) is the center of the bottom, z is the bottom height.
# ======================================

def draw_box(x, y, z, width, depth, height, color):

    w = width / 2
    d = depth / 2
    h = height

    glPushMatrix()
    glTranslatef(x, y, z)

    glBegin(GL_QUADS)

    # Top face
    glColor3f(*shade(color, TOP_LIGHT))
    glVertex3f(-w, -d, h)
    glVertex3f(w, -d, h)
    glVertex3f(w, d, h)
    glVertex3f(-w, d, h)

    # Front face (looks toward the camera)
    glColor3f(*shade(color, FRONT_LIGHT))
    glVertex3f(-w, -d, 0)
    glVertex3f(w, -d, 0)
    glVertex3f(w, -d, h)
    glVertex3f(-w, -d, h)

    # Back face
    glColor3f(*shade(color, BACK_LIGHT))
    glVertex3f(-w, d, 0)
    glVertex3f(w, d, 0)
    glVertex3f(w, d, h)
    glVertex3f(-w, d, h)

    # Left face
    glColor3f(*shade(color, LEFT_LIGHT))
    glVertex3f(-w, -d, 0)
    glVertex3f(-w, d, 0)
    glVertex3f(-w, d, h)
    glVertex3f(-w, -d, h)

    # Right face
    glColor3f(*shade(color, RIGHT_LIGHT))
    glVertex3f(w, -d, 0)
    glVertex3f(w, d, 0)
    glVertex3f(w, d, h)
    glVertex3f(w, -d, h)

    # Bottom face
    glColor3f(*shade(color, BOTTOM_LIGHT))
    glVertex3f(-w, -d, 0)
    glVertex3f(w, -d, 0)
    glVertex3f(w, d, 0)
    glVertex3f(-w, d, 0)

    glEnd()

    glPopMatrix()


# ======================================
# DRAW A LOW-POLY BALL (muzzle flash, shield token icon)
# The ball is cut into "slices" (like an orange) and "stacks"
# (like floors of a building). Every small piece is one quad.
# Each quad gets a brightness from how much it faces the light.
# ======================================

def draw_lowpoly_ball(radius, color, slices=8, stacks=6):

    lx, ly, lz = LIGHT_DIRECTION

    glBegin(GL_QUADS)

    for i in range(stacks):

        # Two latitude angles: bottom and top of this stack
        lat1 = math.pi * (i / stacks - 0.5)
        lat2 = math.pi * ((i + 1) / stacks - 0.5)

        for j in range(slices):

            # Two longitude angles: left and right of this slice
            lon1 = 2 * math.pi * j / slices
            lon2 = 2 * math.pi * (j + 1) / slices

            # The 4 corners of this piece (on a ball of radius 1)
            corners = [
                ball_point(lat1, lon1),
                ball_point(lat1, lon2),
                ball_point(lat2, lon2),
                ball_point(lat2, lon1)
            ]

            # Middle direction of the piece = its "normal"
            mid_lat = (lat1 + lat2) / 2
            mid_lon = (lon1 + lon2) / 2
            nx, ny, nz = ball_point(mid_lat, mid_lon)

            # How much this piece faces the light (0 = not at all)
            facing = max(0.0, nx * lx + ny * ly + nz * lz)

            glColor3f(*shade(color, 0.45 + 0.65 * facing))

            for cx, cy, cz in corners:
                glVertex3f(cx * radius, cy * radius, cz * radius)

    glEnd()


def ball_point(latitude, longitude):

    # Convert two angles into a point on a ball of radius 1
    x = math.cos(latitude) * math.cos(longitude)
    y = math.cos(latitude) * math.sin(longitude)
    z = math.sin(latitude)

    return x, y, z
