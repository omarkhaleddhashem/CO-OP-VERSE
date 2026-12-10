
# ==========================================
# BULLET.PY
# One tank shell.
#
# A bullet starts at the barrel tip, keeps the angle of the tank
# that fired it, and flies in a straight line:
#     x += speed * cos(angle)
#     y += speed * sin(angle)
# It is drawn as a small glowing box with a fading trail behind it.
#
#
# ==========================================

import math
from OpenGL.GL import *

from GameComponents.Shapes import draw_box, shade
from GameComponents.Collision import circle_hits_circle


class Bullet:

    def __init__(self, x, y, z, angle, owner):

        self.x = x
        self.y = y
        self.z = z              # height (same as the barrel)
        self.angle = angle      # direction of flight (degrees)
        self.owner = owner      # the tank that fired it (it can't hit itself)

        self.speed = 0.25       # units per frame
        self.radius = 0.1       # size used for collisions
        self.alive = True       # False = remove this bullet
        self.hit_tank = False   # True if it damaged a tank (bigger explosion)
        self.damage = 20        # health taken from a tank it hits

        # Colors come from the tank that fired it (blue or red)
        r, g, b = owner.color
        self.color = shade(owner.color, 1.25)        # bright shell
        self.glow_color = (                          # lighter, for the trail
            (r + 1) / 2,
            (g + 1) / 2,
            (b + 1) / 2
        )
        self.trail_length = 0.8


    # ======================================
    # MOVE THE BULLET AND CHECK WHAT IT HITS
    # arena = walls and obstacles
    # tanks = list of both tanks
    # ======================================

    def update(self, arena, tanks):

        radians = math.radians(self.angle)

        self.x += self.speed * math.cos(radians)
        self.y += self.speed * math.sin(radians)

        # 1) Walls: keep_inside() returns a different position
        #    when the bullet has gone past a wall
        inside_x, inside_y = arena.keep_inside(self.x, self.y, self.radius)

        if inside_x != self.x or inside_y != self.y:
            self.alive = False
            return

        # 2) Crates and barriers
        if arena.bullet_hits_obstacle(self.x, self.y, self.radius):
            self.alive = False
            return

        # 3) Tanks (a tank cannot hit itself)
        for tank in tanks:

            # Skip the tank that fired it, and destroyed tanks
            if tank is self.owner or tank.health == 0:
                continue

            if circle_hits_circle(self.x, self.y, self.radius,
                                  tank.x, tank.y, tank.radius):

                # take_damage() returns False if a shield blocked it
                self.hit_tank = tank.take_damage(self.damage)

                self.alive = False
                return


    # ======================================
    # DRAW THE BULLET
    # ======================================

    def draw(self):

        glPushMatrix()

        # Move to the bullet and turn it to its flight direction
        glTranslatef(self.x, self.y, self.z)
        glRotatef(self.angle, 0, 0, 1)

        # The shell: a small stretched box, centered on the flight line
        draw_box(0, 0, -0.06, 0.30, 0.12, 0.12, self.color)

        # The trail: one line from behind the shell to the shell.
        # Each end has its own color/alpha, and OpenGL blends between
        # them along the line (transparent -> bright, in the tank color).
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glLineWidth(4)

        glBegin(GL_LINES)

        glColor4f(*self.color, 0.0)                 # tail: invisible
        glVertex3f(-self.trail_length, 0, 0)

        glColor4f(*self.glow_color, 0.9)            # head: bright
        glVertex3f(-0.15, 0, 0)

        glEnd()

        glLineWidth(1)
        glDisable(GL_BLEND)

        glPopMatrix()
