
# ==========================================
# ARENA.PY
# The 3D battlefield: ground, concrete floor, floor markings,
# brick perimeter walls, corner pillars and the obstacles
# (crates and barriers).
#
# Coordinates:  x = left/right,  y = back/forward,  z = up
# The arena is centered on (0, 0). Floor is at z = 0.
#
# ==========================================

import math
from OpenGL.GL import *

from GameComponents.Shapes import draw_box, shade
from GameComponents.Maps import MAPS


class Arena:

    def __init__(self):

        # Arena dimensions
        self.width = 20
        self.depth = 14
        self.wall_height = 2
        self.wall_thickness = 0.5

        # Floor tiles (2 x 2 units each)
        self.tile_size = 2

        # Colors
        self.ground_color = (0.30, 0.27, 0.20)      # dirt around the arena
        self.floor_color = (0.42, 0.43, 0.44)       # concrete
        self.floor_color_2 = (0.38, 0.39, 0.40)     # second tile shade
        self.grout_color = (0.28, 0.29, 0.30)       # lines between tiles
        self.wall_color = (0.72, 0.30, 0.12)        # orange brick
        self.mortar_color = (0.45, 0.17, 0.07)      # lines between bricks
        self.cap_color = (0.62, 0.60, 0.56)         # concrete on top of walls
        self.marking_color = (0.85, 0.70, 0.15)     # yellow paint

        # Where each player starts, and their colors
        self.player1_spawn = (-8, 0)
        self.player2_spawn = (8, 0)
        self.player1_color = (0.20, 0.45, 0.95)     # blue
        self.player2_color = (0.90, 0.20, 0.15)     # red

        # Which map is loaded, and its crates and barriers
        self.map_number = 1
        self.obstacles = []
        self.load_map(1)


    # ======================================
    # LOAD A MAP (1, 2 or 3)
    # Copies the map's colors and builds its obstacles.
    # The maps themselves are described in Maps.py.
    # ======================================

    def load_map(self, number):

        game_map = MAPS[number]

        self.map_number = number

        self.ground_color = game_map["ground_color"]
        self.floor_color = game_map["floor_color"]
        self.floor_color_2 = game_map["floor_color_2"]
        self.grout_color = game_map["grout_color"]
        self.wall_color = game_map["wall_color"]
        self.mortar_color = game_map["mortar_color"]
        self.cap_color = game_map["cap_color"]

        # Call the map's function to get a new list of obstacles
        self.obstacles = game_map["obstacles"]()


    # ======================================
    # DRAW THE GROUND AROUND THE ARENA
    # A big flat quad slightly under the floor so the
    # arena does not float in empty black space.
    # ======================================

    def draw_ground(self):

        glColor3f(*self.ground_color)

        glBegin(GL_QUADS)
        glVertex3f(-60, -40, -0.02)
        glVertex3f(60, -40, -0.02)
        glVertex3f(60, 40, -0.02)
        glVertex3f(-60, 40, -0.02)
        glEnd()


    # ======================================
    # DRAW ARENA FLOOR
    # Checkerboard of concrete tiles + darker grout lines.
    # ======================================

    def draw_floor(self):

        half_w = self.width / 2
        half_d = self.depth / 2
        t = self.tile_size

        columns = int(self.width / t)
        rows = int(self.depth / t)

        # Tiles
        glBegin(GL_QUADS)

        for col in range(columns):
            for row in range(rows):

                x1 = -half_w + col * t
                y1 = -half_d + row * t

                if (col + row) % 2 == 0:
                    glColor3f(*self.floor_color)
                else:
                    glColor3f(*self.floor_color_2)

                glVertex3f(x1, y1, 0)
                glVertex3f(x1 + t, y1, 0)
                glVertex3f(x1 + t, y1 + t, 0)
                glVertex3f(x1, y1 + t, 0)

        glEnd()

        # Grout lines between tiles (a tiny bit above the floor)
        glLineWidth(1)
        glColor3f(*self.grout_color)

        glBegin(GL_LINES)

        for col in range(columns + 1):
            x = -half_w + col * t
            glVertex3f(x, -half_d, 0.01)
            glVertex3f(x, half_d, 0.01)

        for row in range(rows + 1):
            y = -half_d + row * t
            glVertex3f(-half_w, y, 0.01)
            glVertex3f(half_w, y, 0.01)

        glEnd()


    # ======================================
    # DRAW FLOOR MARKINGS
    # Center circle, dashed center line and the two spawn pads.
    # ======================================

    def draw_markings(self):

        z = 0.02
        half_d = self.depth / 2

        glLineWidth(3)
        glColor3f(*self.marking_color)

        # Center circle (made of 40 short lines)
        glBegin(GL_LINE_LOOP)
        for i in range(40):
            angle = 2 * math.pi * i / 40
            glVertex3f(2.2 * math.cos(angle), 2.2 * math.sin(angle), z)
        glEnd()

        # Dashed center line
        glBegin(GL_LINES)
        y = -half_d + 0.3
        while y < half_d - 0.3:
            glVertex3f(0, y, z)
            glVertex3f(0, min(y + 0.5, half_d - 0.3), z)
            y += 1.0
        glEnd()

        # Spawn pads, one per player
        self.draw_spawn_pad(*self.player1_spawn, self.player1_color)
        self.draw_spawn_pad(*self.player2_spawn, self.player2_color)

        glLineWidth(1)


    def draw_spawn_pad(self, x, y, color):

        size = 1.3
        z = 0.015

        # Dark filled square in the player color
        glColor3f(*shade(color, 0.35))
        glBegin(GL_QUADS)
        glVertex3f(x - size, y - size, z)
        glVertex3f(x + size, y - size, z)
        glVertex3f(x + size, y + size, z)
        glVertex3f(x - size, y + size, z)
        glEnd()

        # Bright outline
        glColor3f(*color)
        glBegin(GL_LINE_LOOP)
        glVertex3f(x - size, y - size, z + 0.01)
        glVertex3f(x + size, y - size, z + 0.01)
        glVertex3f(x + size, y + size, z + 0.01)
        glVertex3f(x - size, y + size, z + 0.01)
        glEnd()


    # ======================================
    # DRAW ONE BRICK WALL
    # The wall is built along the x axis around (0, 0),
    # then moved and rotated into place with glTranslatef/glRotatef.
    # ======================================

    def draw_wall(self, x, y, length, angle):

        h = self.wall_height
        t = self.wall_thickness

        glPushMatrix()

        glTranslatef(x, y, 0)
        glRotatef(angle, 0, 0, 1)

        # Brick body
        draw_box(0, 0, 0, length, t, h, self.wall_color)

        # Concrete cap on top (a bit wider than the wall)
        draw_box(0, 0, h, length + 0.1, t + 0.15, 0.15, self.cap_color)

        # Brick pattern on both long sides
        self.draw_brick_lines(length, t / 2 + 0.01)
        self.draw_brick_lines(length, -(t / 2 + 0.01))

        glPopMatrix()


    def draw_brick_lines(self, length, side_y):

        brick_length = 0.8
        brick_height = 0.4
        half = length / 2

        glLineWidth(1)
        glColor3f(*self.mortar_color)

        glBegin(GL_LINES)

        rows = int(self.wall_height / brick_height)

        for row in range(rows):

            z1 = row * brick_height
            z2 = z1 + brick_height

            # Horizontal line between brick rows
            glVertex3f(-half, side_y, z1)
            glVertex3f(half, side_y, z1)

            # Vertical joints, shifted by half a brick every other row
            offset = (brick_length / 2) if row % 2 else 0
            x = -half + offset

            while x < half:
                glVertex3f(x, side_y, z1)
                glVertex3f(x, side_y, z2)
                x += brick_length

        glEnd()


    # ======================================
    # DRAW ARENA WALLS
    # ======================================

    def draw_walls(self):

        half_w = self.width / 2
        half_d = self.depth / 2

        # Front and back walls (along x)
        self.draw_wall(0, -half_d, self.width, 0)
        self.draw_wall(0, half_d, self.width, 0)

        # Left and right walls (rotated 90 degrees)
        self.draw_wall(-half_w, 0, self.depth, 90)
        self.draw_wall(half_w, 0, self.depth, 90)

        # Corner pillars (a bit taller and darker)
        pillar_color = shade(self.wall_color, 0.8)

        for cx in (-half_w, half_w):
            for cy in (-half_d, half_d):
                draw_box(cx, cy, 0, 0.9, 0.9, self.wall_height + 0.4, pillar_color)
                draw_box(cx, cy, self.wall_height + 0.4, 1.0, 1.0, 0.15, self.cap_color)


    # ======================================
    # DRAW ALL OBSTACLES
    # ======================================

    def draw_obstacles(self):

        for obstacle in self.obstacles:
            obstacle.draw()


    # ======================================
    # KEEP A ROUND OBJECT INSIDE THE WALLS
    # Takes a position and a radius, returns the corrected position.
    # The inner side of each wall is half a wall thickness in
    # from the arena edge.
    # ======================================

    def keep_inside(self, x, y, radius):

        limit_x = self.width / 2 - self.wall_thickness / 2 - radius
        limit_y = self.depth / 2 - self.wall_thickness / 2 - radius

        # Clamp: if a value goes past a limit, put it back on the limit
        x = max(-limit_x, min(limit_x, x))
        y = max(-limit_y, min(limit_y, y))

        return x, y


    # ======================================
    # IS A ROUND OBJECT TOUCHING ANY OBSTACLE?
    # ======================================

    def circle_hits_obstacle(self, x, y, radius):

        for obstacle in self.obstacles:

            if obstacle.hits_circle(x, y, radius):
                return True

        return False


    # ======================================
    # IS A BULLET TOUCHING AN OBSTACLE THAT STOPS BULLETS?
    # Same test as for tanks, but only obstacles with
    # blocks_bullets = True count (right now that is all of them).
    # ======================================

    def bullet_hits_obstacle(self, x, y, radius):

        for obstacle in self.obstacles:

            if obstacle.blocks_bullets and obstacle.hits_circle(x, y, radius):
                return True

        return False


    # ======================================
    # DRAW COMPLETE ARENA
    # ======================================

    def draw(self):

        glEnable(GL_DEPTH_TEST)

        self.draw_ground()
        self.draw_floor()
        self.draw_markings()
        self.draw_walls()
        self.draw_obstacles()
