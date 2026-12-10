
# ==========================================
# POWERUPS.PY
# Power-up tokens that appear in the arena during multiplayer.
# Drive over a token to collect it:
#
#   HEALTH (green)  -> health back to full
#   RAPID  (yellow) -> shoot twice as fast for 5 seconds
#   SHIELD (blue)   -> bubble that blocks ALL damage for 10 seconds
#   ROCKET (red)    -> airstrike: 4 rockets fall on the enemy tank,
#                      each one takes 1 health bar (20 health)
#
# Token:          one token lying in the arena (spins and floats)
# Rocket:         one falling rocket that follows its target
# PowerUpManager: spawns tokens, checks pickups, runs the rockets
#
# ==========================================

import math
import random
from OpenGL.GL import *

from GameComponents.Shapes import draw_box, draw_lowpoly_ball
from GameComponents.Collision import circle_hits_circle
from GameComponents.Tank import draw_cylinder
from GameComponents.Effects import Explosion


# Color of each kind of token
TOKEN_COLORS = {
    "HEALTH": (0.20, 0.85, 0.30),
    "RAPID": (1.00, 0.80, 0.10),
    "SHIELD": (0.25, 0.80, 1.00),
    "ROCKET": (1.00, 0.30, 0.10),
}

FPS = 60   # frames per second, to turn seconds into frames


# ==========================================
# ONE TOKEN
# ==========================================

class Token:

    def __init__(self, kind, x, y):

        self.kind = kind
        self.x = x
        self.y = y
        self.radius = 0.7           # pickup size
        self.color = TOKEN_COLORS[kind]
        self.age = 0                # frames alive (drives the animation)

    def update(self):

        self.age += 1

    # ======================================
    # DRAW: a spinning, floating coin with an icon on top,
    # and a pulsing ring on the floor under it
    # ======================================

    def draw(self):

        spin = self.age * 3                              # degrees
        hover = 0.45 + 0.12 * math.sin(self.age * 0.08)  # up and down

        # Pulsing ring on the floor
        ring = 0.75 + 0.08 * math.sin(self.age * 0.15)
        glLineWidth(2)
        glColor3f(*self.color)
        glBegin(GL_LINE_LOOP)
        for i in range(24):
            a = 2 * math.pi * i / 24
            glVertex3f(self.x + ring * math.cos(a), self.y + ring * math.sin(a), 0.03)
        glEnd()
        glLineWidth(1)

        glPushMatrix()
        glTranslatef(self.x, self.y, hover)
        glRotatef(spin, 0, 0, 1)
        glScalef(1.5, 1.5, 1.5)         # make the token easy to see

        # The coin (a short standing cylinder)
        draw_cylinder(0.38, 0.10, 16, self.color, vertical=True)

        # The icon on top of the coin
        glTranslatef(0, 0, 0.10)
        self.draw_icon()

        glPopMatrix()

    def draw_icon(self):

        white = (0.95, 0.95, 0.95)

        if self.kind == "HEALTH":
            # A plus sign made of two boxes
            draw_box(0, 0, 0, 0.45, 0.13, 0.13, white)
            draw_box(0, 0, 0, 0.13, 0.45, 0.13, white)

        elif self.kind == "RAPID":
            # Two bullets standing side by side
            for bx in (-0.09, 0.09):
                draw_box(bx, 0, 0, 0.10, 0.10, 0.30, self.color)
                draw_box(bx, 0, 0.30, 0.07, 0.07, 0.07, white)

        elif self.kind == "SHIELD":
            # A small glowing ball
            glPushMatrix()
            glTranslatef(0, 0, 0.18)
            draw_lowpoly_ball(0.18, self.color, 8, 6)
            glPopMatrix()

        elif self.kind == "ROCKET":
            # A rocket standing up: body + white tip
            draw_cylinder(0.07, 0.32, 8, white, vertical=True)
            draw_box(0, 0, 0.32, 0.10, 0.10, 0.08, self.color)


# ==========================================
# ONE FALLING ROCKET
# ==========================================

class Rocket:

    def __init__(self, target, delay):

        self.target = target       # the tank it falls on
        self.delay = delay         # frames to wait before it appears
        self.x = target.x
        self.y = target.y
        self.z = 10.0              # starts high in the sky
        self.speed = 0.20          # falling speed per frame
        self.damage = 20           # one health bar
        self.alive = True

    # ======================================
    # MOVE: wait, then fall while following the target
    # Returns True on the frame it hits the ground.
    # ======================================

    def update(self):

        if self.delay > 0:
            self.delay -= 1
            return False

        # Slide toward the target, so a moving tank cannot escape
        self.x += (self.target.x - self.x) * 0.2
        self.y += (self.target.y - self.y) * 0.2

        self.z -= self.speed

        if self.z <= 0.4:
            self.alive = False
            return True

        return False

    # ======================================
    # DRAW: red target circle on the floor that shrinks as the
    # rocket gets closer, plus the rocket and its flame
    # ======================================

    def draw(self):

        if self.delay > 0:
            return

        # Warning circle under the target
        closeness = 1.0 - self.z / 10.0              # 0 = high, 1 = landing
        radius = 1.2 - 0.6 * closeness

        glLineWidth(3)
        glColor3f(1.0, 0.15, 0.1)
        glBegin(GL_LINE_LOOP)
        for i in range(24):
            a = 2 * math.pi * i / 24
            glVertex3f(self.x + radius * math.cos(a), self.y + radius * math.sin(a), 0.04)
        glEnd()
        glLineWidth(1)

        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)

        # Body pointing down: a cylinder turned upside down
        glRotatef(180, 1, 0, 0)
        glTranslatef(0, 0, -0.9)
        draw_cylinder(0.12, 0.9, 10, (0.85, 0.85, 0.85), vertical=True)

        # Red nose at the bottom (rotated frame: bottom = z 0.9)
        draw_box(0, 0, 0.9, 0.16, 0.16, 0.18, (0.9, 0.15, 0.1))

        glPopMatrix()

        # Flame above the rocket (its tail)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glLineWidth(6)
        glBegin(GL_LINES)
        glColor4f(1.0, 0.8, 0.2, 0.9)
        glVertex3f(self.x, self.y, self.z + 0.9)
        glColor4f(1.0, 0.3, 0.0, 0.0)
        glVertex3f(self.x, self.y, self.z + 2.2)
        glEnd()
        glLineWidth(1)
        glDisable(GL_BLEND)


# ==========================================
# POWER-UP MANAGER
# ==========================================

class PowerUpManager:

    def __init__(self):

        self.tokens = []
        self.rockets = []

        self.spawn_interval = 7 * FPS    # a new token every 7 seconds
        self.max_tokens = 2              # at most 2 tokens in the arena
        self.spawn_timer = 4 * FPS       # first token after 4 seconds

    # ======================================
    # CLEAR EVERYTHING (new round)
    # ======================================

    def reset(self):

        self.tokens.clear()
        self.rockets.clear()
        self.spawn_timer = 4 * FPS

    # ======================================
    # FIND A FREE SPOT AND ADD A RANDOM TOKEN
    # ======================================

    def spawn_token(self, arena, tanks):

        for attempt in range(40):

            x = random.uniform(-8.5, 8.5)
            y = random.uniform(-5.5, 5.5)

            # Not inside an obstacle
            if arena.circle_hits_obstacle(x, y, 0.8):
                continue

            # Not right next to a tank or another token
            too_close = False

            for thing in tanks + self.tokens:
                if circle_hits_circle(x, y, 1.5, thing.x, thing.y, 0.5):
                    too_close = True

            if too_close:
                continue

            kind = random.choice(list(TOKEN_COLORS.keys()))
            self.tokens.append(Token(kind, x, y))
            return

    # ======================================
    # APPLY A TOKEN TO THE TANK THAT COLLECTED IT
    # ======================================

    def apply(self, token, tank, enemy):

        if token.kind == "HEALTH":
            tank.health = tank.max_health

        elif token.kind == "RAPID":
            tank.rapid_timer = 5 * FPS

        elif token.kind == "SHIELD":
            tank.shield_timer = 10 * FPS

        elif token.kind == "ROCKET":
            # 4 rockets on the enemy, one every 20 frames
            for i in range(4):
                self.rockets.append(Rocket(enemy, i * 20))

    # ======================================
    # UPDATE EVERY FRAME
    # round_running = False after a tank is destroyed (no new damage)
    # explosions    = the main list, so we can add effects to it
    # sounds        = SoundEffects, for the hit sound
    # ======================================

    def update(self, arena, player1, player2, round_running, explosions, sounds):

        tanks = [player1, player2]

        if not round_running:
            return

        # 1) Spawn new tokens now and then
        self.spawn_timer -= 1

        if self.spawn_timer <= 0:
            self.spawn_timer = self.spawn_interval

            if len(self.tokens) < self.max_tokens:
                self.spawn_token(arena, tanks)

        # 2) Animate tokens and check if a tank drives over one
        for token in self.tokens[:]:          # [:] = loop over a copy

            token.update()

            for tank, enemy in ((player1, player2), (player2, player1)):

                if circle_hits_circle(token.x, token.y, token.radius,
                                      tank.x, tank.y, tank.radius):

                    self.apply(token, tank, enemy)
                    self.tokens.remove(token)

                    # Little flash in the token color
                    explosions.append(Explosion(token.x, token.y, 0.5, token.color, 1.2))
                    break

        # 3) Rockets fall; when one lands it damages its target
        for rocket in self.rockets:

            if rocket.update():

                explosions.append(Explosion(rocket.x, rocket.y, 0.5, (1.0, 0.5, 0.1), 2.0))

                if rocket.target.health > 0 and rocket.target.take_damage(rocket.damage):
                    sounds.play_hit()

        self.rockets = [rocket for rocket in self.rockets if rocket.alive]

    # ======================================
    # DRAW TOKENS AND ROCKETS
    # ======================================

    def draw(self):

        for token in self.tokens:
            token.draw()

        for rocket in self.rockets:
            rocket.draw()
