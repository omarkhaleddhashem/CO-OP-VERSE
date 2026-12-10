
# ==========================================
# OBSTACLES.PY
# The objects placed inside the arena:
#   Crate   -> metal box (blocks tanks and bullets)
#   Barrier -> concrete road barrier (blocks tanks and bullets)
#
# Every obstacle remembers its position (x, y) on the floor
# and has a draw() method and a hits_circle() method that
# tells if a round object (a tank) is touching it.
#
# ==========================================

from OpenGL.GL import *

from GameComponents.Shapes import draw_box, shade
from GameComponents.Collision import circle_hits_rectangle


# ==========================================
# METAL CRATE
# ==========================================

class Crate:

    def __init__(self, x, y, size=1.2, angle=0, z=0):

        self.x = x
        self.y = y

        # Does this obstacle stop bullets? (metal stops bullets)
        self.blocks_bullets = True
        self.z = z            # height of the bottom (lets us stack crates)
        self.size = size
        self.angle = angle    # rotation around the vertical axis (degrees)

        self.body_color = (0.42, 0.48, 0.54)    # steel blue-grey
        self.frame_color = (0.18, 0.20, 0.23)   # dark metal edges

    # ======================================
    # DRAW THE CRATE
    # ======================================

    def draw(self):

        s = self.size

        glPushMatrix()

        # Move to the crate position, then turn it
        glTranslatef(self.x, self.y, self.z)
        glRotatef(self.angle, 0, 0, 1)

        # Main body
        draw_box(0, 0, 0, s, s, s, self.body_color)

        # Metal frame and cross braces on every visible face
        self.draw_frame(s)

        glPopMatrix()

    # ======================================
    # COLLISION: is a circle touching this crate?
    # ======================================

    def hits_circle(self, x, y, radius):

        # A crate stacked on top of others is above the tanks
        if self.z > 0:
            return False

        half = self.size / 2

        return circle_hits_rectangle(
            x, y, radius,
            self.x, self.y,
            half, half,
            self.angle
        )

    # ======================================
    # FOOTPRINT: half width and half depth on the floor
    # (used to draw the small map previews)
    # ======================================

    def footprint(self):

        return self.size / 2, self.size / 2

    # ======================================
    # DRAW THE DARK FRAME LINES
    # ======================================

    def draw_frame(self, s):

        h = s / 2            # half size
        e = h + 0.01         # slightly outside the faces so lines are visible
        i = h - 0.08         # inset for the inner border

        glLineWidth(2)
        glColor3f(*self.frame_color)

        # Front (-y) and back (+y) faces: border + X brace
        for y in (-e, e):

            glBegin(GL_LINE_LOOP)
            glVertex3f(-i, y, 0.08)
            glVertex3f(i, y, 0.08)
            glVertex3f(i, y, s - 0.08)
            glVertex3f(-i, y, s - 0.08)
            glEnd()

            glBegin(GL_LINES)
            glVertex3f(-i, y, 0.08)
            glVertex3f(i, y, s - 0.08)
            glVertex3f(i, y, 0.08)
            glVertex3f(-i, y, s - 0.08)
            glEnd()

        # Left (-x) and right (+x) faces: border + X brace
        for x in (-e, e):

            glBegin(GL_LINE_LOOP)
            glVertex3f(x, -i, 0.08)
            glVertex3f(x, i, 0.08)
            glVertex3f(x, i, s - 0.08)
            glVertex3f(x, -i, s - 0.08)
            glEnd()

            glBegin(GL_LINES)
            glVertex3f(x, -i, 0.08)
            glVertex3f(x, i, s - 0.08)
            glVertex3f(x, i, 0.08)
            glVertex3f(x, -i, s - 0.08)
            glEnd()

        # Top face: border only
        glBegin(GL_LINE_LOOP)
        glVertex3f(-i, -i, s + 0.01)
        glVertex3f(i, -i, s + 0.01)
        glVertex3f(i, i, s + 0.01)
        glVertex3f(-i, i, s + 0.01)
        glEnd()

        glLineWidth(1)


# ==========================================
# CONCRETE BARRIER
# Shape seen from the end (a "Jersey barrier"):
#
#         __        <- narrow top
#        /  \
#       /    \      <- slanted sides
#      |      |     <- straight bottom
#
# We describe one side with 4 points (half width, height)
# and mirror it for the other side.
# ==========================================

class Barrier:

    def __init__(self, x, y, length=3.0, angle=0):

        self.x = x
        self.y = y

        # Does this obstacle stop bullets? (concrete stops bullets)
        self.blocks_bullets = True
        self.length = length
        self.angle = angle

        self.color = (0.72, 0.71, 0.66)         # light concrete
        self.stripe_color = (0.95, 0.75, 0.10)  # yellow warning stripe

        # Profile points: (half width, height)
        self.profile = [
            (0.40, 0.00),
            (0.40, 0.20),
            (0.22, 0.45),
            (0.14, 0.90)
        ]

    # ======================================
    # COLLISION: is a circle touching this barrier?
    # Its footprint is a rectangle: length x (2 x widest half width)
    # ======================================

    def hits_circle(self, x, y, radius):

        half_width = self.profile[0][0]

        return circle_hits_rectangle(
            x, y, radius,
            self.x, self.y,
            self.length / 2, half_width,
            self.angle
        )

    # ======================================
    # FOOTPRINT: half length and half width on the floor
    # ======================================

    def footprint(self):

        return self.length / 2, self.profile[0][0]

    # ======================================
    # DRAW THE BARRIER
    # ======================================

    def draw(self):

        glPushMatrix()

        glTranslatef(self.x, self.y, 0)
        glRotatef(self.angle, 0, 0, 1)

        half = self.length / 2
        p = self.profile

        glBegin(GL_QUADS)

        # Front side (-y) and back side (+y), one quad per profile step
        for k in range(len(p) - 1):

            w1, z1 = p[k]
            w2, z2 = p[k + 1]

            # The straight bottom part gets the yellow stripe
            if k == 0:
                base = self.stripe_color
            else:
                base = self.color

            # Front side
            glColor3f(*shade(base, 0.85))
            glVertex3f(-half, -w1, z1)
            glVertex3f(half, -w1, z1)
            glVertex3f(half, -w2, z2)
            glVertex3f(-half, -w2, z2)

            # Back side
            glColor3f(*shade(base, 0.60))
            glVertex3f(-half, w1, z1)
            glVertex3f(half, w1, z1)
            glVertex3f(half, w2, z2)
            glVertex3f(-half, w2, z2)

        # Flat top
        top_w, top_z = p[-1]

        glColor3f(*shade(self.color, 1.0))
        glVertex3f(-half, -top_w, top_z)
        glVertex3f(half, -top_w, top_z)
        glVertex3f(half, top_w, top_z)
        glVertex3f(-half, top_w, top_z)

        glEnd()

        # The two end caps are polygons with 8 corners
        for end_x, brightness in ((-half, 0.70), (half, 0.55)):

            glColor3f(*shade(self.color, brightness))

            glBegin(GL_POLYGON)

            # Go up the front side...
            for w, z in p:
                glVertex3f(end_x, -w, z)

            # ...and down the back side
            for w, z in reversed(p):
                glVertex3f(end_x, w, z)

            glEnd()

        glPopMatrix()
