
# ==========================================
# TANK.PY
# One 3D tank built from simple parts:
#
#   tracks  -> two long dark boxes with wheels on the sides
#   hull    -> the body, a box with sloped front and back
#   turret  -> the smaller sloped box on top
#   barrel  -> a cylinder pointing forward
#   hatch   -> small cylinder on the turret
#   antenna -> a thin line
#
# The tank is built around its own center (0, 0) facing +x.
# Then glTranslatef moves it to (x, y) and glRotatef turns it
# to self.angle. To move the tank we only change x, y and angle.
#
# ==========================================

import math
from OpenGL.GL import *

from GameComponents.Shapes import draw_box, draw_lowpoly_ball, shade
from GameComponents.Collision import circle_hits_circle
from GameComponents.Bullet import Bullet
from GameComponents.Effects import draw_shield_bubble


class Tank:

    def __init__(self, x, y, angle, color, controls):

        # Position on the floor and the direction it faces (degrees)
        # angle 0 = facing +x (right),  angle 180 = facing -x (left)
        self.x = x
        self.y = y
        self.angle = angle

        # Remember the start position, so reset() can put the tank back
        self.start_x = x
        self.start_y = y
        self.start_angle = angle

        # Keyboard keys for this player, a dictionary like:
        # {"forward": K_w, "backward": K_s, "left": K_a, "right": K_d,
        #  "shoot": K_SPACE}
        self.controls = controls

        # Movement settings (per frame, the game runs at 60 frames/second)
        self.speed = 0.08         # units moved forward/backward each frame
        self.turn_speed = 2.5     # degrees turned each frame

        # The tank is treated as a circle of this radius when
        # checking walls, obstacles and the other tank
        self.radius = 0.75

        # Shooting settings
        self.cooldown_time = 30   # frames between shots (30 = half a second)
        self.cooldown = 0         # frames left before the tank can shoot again
        self.flash_timer = 0      # frames left to show the muzzle flash

        # Health (shown as a health bar in HUD.py)
        self.max_health = 100
        self.health = 100
        self.hit_timer = 0        # frames left to blink after being hit

        # Power-up timers (frames left; 0 = not active)
        self.rapid_timer = 0      # double fire rate
        self.shield_timer = 0     # blocks all damage

        # Skin: an OpenGL texture id, or None for the plain color
        self.skin_texture = None

        # Size multiplier for the whole tank (glScalef)
        self.scale = 0.9

        # Colors
        self.color = color                      # main body color
        self.dark_color = shade(color, 0.65)    # details
        self.track_color = (0.14, 0.14, 0.15)   # rubber tracks
        self.wheel_color = (0.30, 0.30, 0.32)   # metal wheels
        self.barrel_color = (0.22, 0.23, 0.25)  # gun metal

        # Size of the parts
        self.track_length = 1.9
        self.track_width = 0.35
        self.track_height = 0.40
        self.track_offset = 0.55    # distance of each track from the center

        self.hull_height = 0.35
        self.turret_height = 0.32
        self.barrel_length = 1.0
        self.barrel_radius = 0.07


    # ======================================
    # UPDATE: READ KEYS, TURN AND MOVE
    # keys  = pygame.key.get_pressed() (True for every held key)
    # arena = the Arena (walls and obstacles)
    # other_tank = the enemy tank, so the two tanks cannot overlap
    # ======================================

    def update(self, keys, arena, other_tank):

        # Count down the "just got hit" blink
        if self.hit_timer > 0:
            self.hit_timer -= 1

        # Count down the power-ups
        if self.rapid_timer > 0:
            self.rapid_timer -= 1

        if self.shield_timer > 0:
            self.shield_timer -= 1

        # 1) Rotation: left key turns counter-clockwise (angle grows),
        #    right key turns clockwise (angle shrinks)
        if keys[self.controls["left"]]:
            self.angle += self.turn_speed

        if keys[self.controls["right"]]:
            self.angle -= self.turn_speed

        # Keep the angle between 0 and 360 (easier to read when printing)
        self.angle = self.angle % 360

        # 2) Movement: +1 = forward, -1 = backward, 0 = stand still
        direction = 0

        if keys[self.controls["forward"]]:
            direction += 1

        if keys[self.controls["backward"]]:
            direction -= 1

        # 3) Move along the direction the tank is facing.
        #    cos(angle) gives the x part, sin(angle) gives the y part.
        radians = math.radians(self.angle)

        move_x = direction * self.speed * math.cos(radians)
        move_y = direction * self.speed * math.sin(radians)

        # 4) Move one axis at a time. If the new position hits something,
        #    undo only that axis. This lets the tank slide along a wall
        #    or obstacle instead of getting stuck on it.
        self.x += move_x
        if self.is_blocked(arena, other_tank):
            self.x -= move_x

        self.y += move_y
        if self.is_blocked(arena, other_tank):
            self.y -= move_y

        # 5) Do not leave the arena
        self.x, self.y = arena.keep_inside(self.x, self.y, self.radius)


    # ======================================
    # RESET FOR A NEW ROUND
    # Back to the spawn pad, full health, all timers cleared.
    # ======================================

    def reset(self):

        self.x = self.start_x
        self.y = self.start_y
        self.angle = self.start_angle

        self.health = self.max_health
        self.cooldown = 0
        self.flash_timer = 0
        self.hit_timer = 0
        self.rapid_timer = 0
        self.shield_timer = 0


    # ======================================
    # TAKE DAMAGE (called by a bullet or rocket that hits this tank)
    # ======================================

    def take_damage(self, amount):

        # The shield blocks everything
        if self.shield_timer > 0:
            return False

        self.health = max(0, self.health - amount)
        self.hit_timer = 16

        return True     # True = the damage was really taken


    # ======================================
    # SHOOTING
    # Returns a new Bullet if the shoot key is held and the cooldown
    # is finished, otherwise returns None.
    # ======================================

    def try_shoot(self, keys):

        # Count down the timers once per frame
        if self.cooldown > 0:
            self.cooldown -= 1

        if self.flash_timer > 0:
            self.flash_timer -= 1

        # Can we shoot now?
        if keys[self.controls["shoot"]] and self.cooldown == 0:

            # Rapid fire power-up: half the waiting time = double fire rate
            if self.rapid_timer > 0:
                self.cooldown = self.cooldown_time // 2
            else:
                self.cooldown = self.cooldown_time
            self.flash_timer = 6

            tip_x, tip_y = self.get_barrel_tip()

            return Bullet(tip_x, tip_y, self.get_barrel_height(), self.angle, self)

        return None


    # ======================================
    # IS THE TANK TOUCHING AN OBSTACLE OR THE OTHER TANK?
    # ======================================

    def is_blocked(self, arena, other_tank):

        # Crates and barriers
        if arena.circle_hits_obstacle(self.x, self.y, self.radius):
            return True

        # The enemy tank (both tanks are circles)
        if circle_hits_circle(
            self.x, self.y, self.radius,
            other_tank.x, other_tank.y, other_tank.radius
        ):
            return True

        return False


    # ======================================
    # DRAW THE WHOLE TANK
    # ======================================

    def draw(self):

        # A destroyed tank is not drawn (it blew up)
        if self.health == 0:
            return

        # Blink after being hit: skip drawing on some frames
        # (2 frames hidden, 2 frames shown, ...)
        if self.hit_timer % 4 >= 2:
            return

        glPushMatrix()

        # Move the tank to its position, then turn it
        glTranslatef(self.x, self.y, 0)
        glRotatef(self.angle, 0, 0, 1)
        glScalef(self.scale, self.scale, self.scale)

        self.draw_tracks()
        self.draw_hull()
        self.draw_turret()

        glPopMatrix()

        # Shield power-up: bubble around the tank
        # (it blinks during its last 2 seconds as a warning)
        if self.shield_timer > 0:
            if self.shield_timer > 120 or self.shield_timer % 20 < 10:
                draw_shield_bubble(self.x, self.y, 1.1, self.shield_timer)


    # ======================================
    # SKIN ON / OFF
    # Only the hull and turret get the skin, so texturing is
    # switched on just around those two parts.
    # ======================================

    def start_skin(self):

        if self.skin_texture is not None:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.skin_texture)

    def stop_skin(self):

        if self.skin_texture is not None:
            glDisable(GL_TEXTURE_2D)


    # ======================================
    # TRACKS AND WHEELS
    # ======================================

    def draw_tracks(self):

        for side in (-1, 1):

            track_y = side * self.track_offset

            # The track itself
            draw_box(
                0, track_y, 0,
                self.track_length,
                self.track_width,
                self.track_height,
                self.track_color
            )

            # 5 wheels on the outer side of the track
            outer_y = track_y + side * (self.track_width / 2 + 0.01)

            for i in range(5):
                wheel_x = -0.72 + i * 0.36
                self.draw_wheel(wheel_x, outer_y, 0.2, 0.14)


    def draw_wheel(self, x, y, z, radius):

        # A flat circle (polygon with 12 corners) standing up
        # in the x-z plane, plus a small dark hub in the middle.
        glColor3f(*self.wheel_color)

        glBegin(GL_POLYGON)
        for i in range(12):
            a = 2 * math.pi * i / 12
            glVertex3f(x + radius * math.cos(a), y, z + radius * math.sin(a))
        glEnd()

        glColor3f(*self.track_color)

        glBegin(GL_POLYGON)
        for i in range(8):
            a = 2 * math.pi * i / 8
            glVertex3f(x + 0.04 * math.cos(a), y * 1.01, z + 0.04 * math.sin(a))
        glEnd()


    # ======================================
    # HULL (BODY)
    # ======================================

    def draw_hull(self):

        bottom = self.track_height - 0.15

        # Main body: wide at the bottom, sloped at front and back
        self.start_skin()

        draw_tapered_box(
            0, bottom,
            1.8, 1.4,        # length at the bottom, length at the top
            1.05, 0.95,      # width at the bottom, width at the top
            self.hull_height,
            self.color,
            textured=self.skin_texture is not None
        )

        self.stop_skin()

        # Mud guards over the tracks (thin dark plates)
        for side in (-1, 1):
            draw_box(
                0, side * self.track_offset, self.track_height,
                self.track_length + 0.05, self.track_width + 0.04, 0.05,
                self.dark_color
            )


    # ======================================
    # TURRET, HATCH, ANTENNA AND BARREL
    # ======================================

    def draw_turret(self):

        turret_z = self.track_height - 0.15 + self.hull_height

        glPushMatrix()

        # The turret sits a little behind the middle of the hull
        glTranslatef(-0.1, 0, turret_z)

        self.start_skin()

        draw_tapered_box(
            0, 0,
            0.95, 0.70,
            0.80, 0.62,
            self.turret_height,
            shade(self.color, 1.1),
            textured=self.skin_texture is not None
        )

        self.stop_skin()

        # Hatch on top
        glPushMatrix()
        glTranslatef(-0.12, 0.12, self.turret_height)
        draw_cylinder(0.14, 0.06, 10, self.dark_color, vertical=True)
        glPopMatrix()

        # Antenna (a thin line going up from the back of the turret)
        glLineWidth(2)
        glColor3f(0.10, 0.10, 0.10)
        glBegin(GL_LINES)
        glVertex3f(-0.3, -0.22, self.turret_height)
        glVertex3f(-0.38, -0.22, self.turret_height + 0.7)
        glEnd()
        glLineWidth(1)

        # Barrel: starts at the front of the turret and points along +x
        glPushMatrix()
        glTranslatef(0.3, 0, self.turret_height / 2)

        draw_cylinder(self.barrel_radius, self.barrel_length, 10, self.barrel_color)

        # Muzzle at the end of the barrel (a bit thicker)
        glTranslatef(self.barrel_length, 0, 0)
        draw_cylinder(self.barrel_radius * 1.5, 0.18, 10, self.barrel_color)

        # Muzzle flash: a bright ball in the tank color for a few frames
        if self.flash_timer > 0:
            glTranslatef(0.25, 0, 0)
            r, g, b = self.color
            flash_color = ((r + 1) / 2, (g + 1) / 2, (b + 1) / 2)   # lighter tank color
            draw_lowpoly_ball(0.22, flash_color, 6, 4)

        glPopMatrix()

        glPopMatrix()


    # ======================================
    # BARREL TIP POSITION (where bullets start)
    # Uses sin/cos to turn the tank angle into a direction.
    # ======================================

    def get_barrel_tip(self):

        distance = (-0.1 + 0.3 + self.barrel_length + 0.18) * self.scale
        radians = math.radians(self.angle)

        tip_x = self.x + distance * math.cos(radians)
        tip_y = self.y + distance * math.sin(radians)

        return tip_x, tip_y


    # ======================================
    # BARREL HEIGHT ABOVE THE FLOOR (bullets fly at this height)
    # hull bottom + hull + half the turret, times the tank scale
    # ======================================

    def get_barrel_height(self):

        turret_z = self.track_height - 0.15 + self.hull_height

        return (turret_z + self.turret_height / 2) * self.scale


# ==========================================
# HELPER: TAPERED BOX
# Like a box, but the top can be shorter/narrower than the bottom,
# which gives sloped sides (good for tank hulls and turrets).
# (x, z) = center of the bottom along x, and the bottom height.
# ==========================================

def draw_tapered_box(x, z, bottom_length, top_length,
                     bottom_width, top_width, height, color, textured=False):

    bl = bottom_length / 2
    tl = top_length / 2
    bw = bottom_width / 2
    tw = top_width / 2
    h = height

    # 4 bottom corners and 4 top corners
    b1 = (x - bl, -bw, z)
    b2 = (x + bl, -bw, z)
    b3 = (x + bl, bw, z)
    b4 = (x - bl, bw, z)

    t1 = (x - tl, -tw, z + h)
    t2 = (x + tl, -tw, z + h)
    t3 = (x + tl, tw, z + h)
    t4 = (x - tl, tw, z + h)

    # Each face: (brightness, 4 corners, which 2 axes the texture uses)
    # A face lying flat uses x and y; a face looking along x uses y and z;
    # a face looking along y uses x and z. (0 = x, 1 = y, 2 = z)
    faces = [
        (1.00, (t1, t2, t3, t4), (0, 1)),   # top
        (0.85, (b2, b3, t3, t2), (1, 2)),   # front slope (+x)
        (0.60, (b4, b1, t1, t4), (1, 2)),   # back slope (-x)
        (0.75, (b1, b2, t2, t1), (0, 2)),   # side (-y)
        (0.55, (b3, b4, t4, t3), (0, 2)),   # side (+y)
        (0.40, (b1, b2, b3, b4), (0, 1)),   # bottom
    ]

    # How many times the skin repeats per unit of length
    texture_repeat = 0.9

    glBegin(GL_QUADS)

    for brightness, corners, (axis_u, axis_v) in faces:

        glColor3f(*shade(color, brightness))

        for corner in corners:

            # Texture coordinate = position of the corner on the
            # two axes of this face (so the pattern is not stretched)
            if textured:
                glTexCoord2f(corner[axis_u] * texture_repeat,
                             corner[axis_v] * texture_repeat)

            glVertex3f(*corner)

    glEnd()


# ==========================================
# HELPER: CYLINDER
# Made of "segments" thin quads around a circle, plus a cap at the end.
# Lying along +x by default (barrel), or standing along +z (hatch).
# ==========================================

def draw_cylinder(radius, length, segments, color, vertical=False):

    glPushMatrix()

    # A standing cylinder is the same shape turned up by -90 around y
    if vertical:
        glRotatef(-90, 0, 1, 0)

    # Side quads
    glBegin(GL_QUADS)

    for i in range(segments):

        a1 = 2 * math.pi * i / segments
        a2 = 2 * math.pi * (i + 1) / segments

        # Brighter on the upper side (fake light from above)
        middle = (a1 + a2) / 2
        glColor3f(*shade(color, 0.75 + 0.35 * math.sin(middle)))

        glVertex3f(0, radius * math.cos(a1), radius * math.sin(a1))
        glVertex3f(length, radius * math.cos(a1), radius * math.sin(a1))
        glVertex3f(length, radius * math.cos(a2), radius * math.sin(a2))
        glVertex3f(0, radius * math.cos(a2), radius * math.sin(a2))

    glEnd()

    # End cap
    glColor3f(*shade(color, 0.6))

    glBegin(GL_POLYGON)
    for i in range(segments):
        a = 2 * math.pi * i / segments
        glVertex3f(length, radius * math.cos(a), radius * math.sin(a))
    glEnd()

    glPopMatrix()
