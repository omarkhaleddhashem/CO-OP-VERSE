# ==========================================
# STICKMAN.PY
# One fighter: where it is, how it moves, how it attacks, and how it is drawn.
#
# Drawing uses the Lab 5 transformations:
#   glTranslatef  - move the whole stickman to (x, y)
#   glScalef(-1)  - mirror it so it faces left or right
#   glRotatef     - swing each arm and leg around its joint
#   glPushMatrix / glPopMatrix - so one limb's rotation does not affect the next
# ==========================================

import math
from OpenGL.GL import *

from GameComponents.Drawing import draw_circle, draw_line
from GameComponents.Appearance import draw_accessory

GROUND_Y = 88            # y of the grass line in the background picture
LEFT_WALL = 30
RIGHT_WALL = 770

WALK_SPEED = 4
JUMP_SPEED = 14
GRAVITY = 0.8
MIN_GAP = 40             # fighters can't stand closer than this

# Body sizes (pixels)
HIP_Y = 48               # hips are 48 px above the feet
SHOULDER_Y = 90
HEAD_Y = 108
HEAD_RADIUS = 13
LEG_LENGTH = 48
ARM_LENGTH = 38
LINE_WIDTH = 5

# Attacks: how long they last, on which frame they hit, how far they reach, damage
ATTACKS = {
    "punch": {"frames": 16, "hit_frame": 8,  "reach": 60, "damage": 8},
    "kick":  {"frames": 24, "hit_frame": 12, "reach": 75, "damage": 12},
}
MAX_HEALTH = 100


class Stickman:

    def __init__(self, x, facing, color, accessory, keys=None):
        self.start_x = x
        self.start_facing = facing
        self.color = color
        self.accessory = accessory
        self.keys = keys                  # dictionary from Controls.py (None = no player)
        self.ground_y = GROUND_Y          # the floor this fighter stands on
        self.reset()

    def reset(self):
        # Put the fighter back at the start of a round
        self.x = self.start_x
        self.y = self.ground_y
        self.vx = 0
        self.vy = 0
        self.facing = self.start_facing   # 1 = looking right, -1 = looking left
        self.health = MAX_HEALTH
        self.attack = None                # "punch", "kick" or None
        self.attack_timer = 0
        self.blocking = False
        self.hurt_timer = 0               # > 0 means just got hit (flash + can't act)
        self.walk_time = 0                # drives the leg swing animation
        self.anim_time = 0                # always counts up (breathing)

    # ======================================
    # HELPERS
    # ======================================

    def on_ground(self):
        return self.y <= self.ground_y

    def is_knocked_out(self):
        return self.health <= 0

    def start_attack(self, kind):
        if self.attack is None:
            self.attack = kind
            self.attack_timer = 0

    # ======================================
    # UPDATE (called once per frame)
    # keys = pygame.key.get_pressed()  (None on the loading screen)
    # Returns the damage dealt to "other" this frame (0 if none).
    # ======================================

    def update(self, keys, other):
        self.anim_time += 1
        damage = 0

        # 1. Read the keyboard (only if we can act)
        can_act = keys is not None and self.keys is not None \
            and self.hurt_timer == 0 and not self.is_knocked_out()
        moving = False
        self.blocking = False

        if can_act:
            k = self.keys
            if keys[k["block"]] and self.on_ground() and self.attack is None:
                self.blocking = True
            elif self.attack is None:
                if keys[k["left"]]:
                    self.x -= WALK_SPEED
                    moving = True
                if keys[k["right"]]:
                    self.x += WALK_SPEED
                    moving = True
                if keys[k["jump"]] and self.on_ground():
                    self.vy = JUMP_SPEED
                if keys[k["punch"]]:
                    self.start_attack("punch")
                elif keys[k["kick"]]:
                    self.start_attack("kick")

        if moving and self.on_ground():
            self.walk_time += 1

        # 2. Physics: gravity, knock-back slowing down, stay inside the arena
        self.vy -= GRAVITY
        self.y += self.vy
        if self.y <= self.ground_y:
            self.y = self.ground_y
            self.vy = 0
        self.x += self.vx
        self.vx *= 0.8
        margin = 70 if self.is_knocked_out() else 0     # lying down takes more room
        self.x = max(LEFT_WALL + margin, min(RIGHT_WALL - margin, self.x))

        # Don't walk through the other fighter (unless jumping over them)
        if other is not None and abs(other.y - self.y) < 60:
            gap = self.x - other.x
            if abs(gap) < MIN_GAP:
                side = 1 if gap > 0 else -1
                self.x = other.x + side * MIN_GAP

        # 3. Always look at the other fighter
        if other is not None and not self.is_knocked_out():
            self.facing = 1 if other.x > self.x else -1

        # 4. Attack in progress
        if self.attack is not None:
            self.attack_timer += 1
            info = ATTACKS[self.attack]
            if self.attack_timer == info["hit_frame"] and other is not None:
                damage = self.try_hit(other, info)
            if self.attack_timer >= info["frames"]:
                self.attack = None

        if self.hurt_timer > 0:
            self.hurt_timer -= 1

        return damage

    def try_hit(self, other, info):
        # Is the other fighter in front of us and close enough?
        distance_in_front = (other.x - self.x) * self.facing
        same_height = abs(other.y - self.y) < 60
        if not (0 < distance_in_front < info["reach"] and same_height):
            return 0
        if other.is_knocked_out():
            return 0

        damage = info["damage"]
        if other.blocking:
            damage = damage // 4          # blocking stops most of the damage
        else:
            other.hurt_timer = 12
            other.attack = None

        other.health = max(0, other.health - damage)
        other.vx = self.facing * 7        # push them back
        return damage

    # ======================================
    # DRAW
    # ======================================

    def limb_angles(self):
        # Returns (back leg, front leg, back arm, front arm) angles in degrees.
        # 0 = pointing straight down, positive = swung forward.
        swing = math.sin(self.walk_time * 0.25) * 30
        breathe = math.sin(self.anim_time * 0.08) * 4

        back_leg, front_leg = -12 - swing, 12 + swing
        back_arm, front_arm = -20 + swing + breathe, 25 - swing - breathe

        if not self.on_ground():                       # jumping
            back_leg, front_leg = -25, 40
            back_arm, front_arm = -130, 140
        if self.blocking:                              # both arms up in front of the face
            back_arm, front_arm = 140, 160
        if self.attack == "punch":
            progress = self.attack_progress()
            front_arm = 25 + 65 * progress                # arm swings up to 90 (straight out)
            back_arm = -30
        if self.attack == "kick":
            progress = self.attack_progress()
            front_leg = 12 + 88 * progress                # leg swings up to 100
            back_leg = -20
            back_arm, front_arm = -60, 50
        return back_leg, front_leg, back_arm, front_arm

    def attack_progress(self):
        # 0 -> 1 until the hit frame, then back to 0 (arm/leg goes out and back)
        info = ATTACKS[self.attack]
        t = self.attack_timer
        hit = info["hit_frame"]
        if t <= hit:
            return t / hit
        return max(0, 1 - (t - hit) / (info["frames"] - hit))

    def draw_limb(self, joint_y, angle, length, color):
        glPushMatrix()
        glTranslatef(0, joint_y, 0)         # move to the joint (hip or shoulder)
        glRotatef(angle, 0, 0, 1)           # swing around the joint
        draw_line(0, 0, 0, -length, color, LINE_WIDTH)
        draw_circle(0, -length, 3.5, color)  # hand / foot
        glPopMatrix()

    def draw(self):
        # White flash when hurt, grey when knocked out
        color = self.color
        if self.hurt_timer > 0 and self.hurt_timer % 4 < 2:
            color = (1, 1, 1)

        glPushMatrix()
        glTranslatef(self.x, self.y, 0)
        glScalef(self.facing, 1, 1)         # mirror: -1 faces left

        if self.is_knocked_out():
            glTranslatef(HEAD_Y * 0.5, 6, 0)   # centre the body on x
            glRotatef(90, 0, 0, 1)            # lie down on the back
            color = tuple(c * 0.6 for c in color)

        back_leg, front_leg, back_arm, front_arm = self.limb_angles()
        lean = 8 if self.attack == "punch" else 0

        # Back arm and leg first, slightly darker, so they look further away
        dark = tuple(c * 0.7 for c in color)
        self.draw_limb(HIP_Y, back_leg, LEG_LENGTH, dark)
        self.draw_limb(SHOULDER_Y, back_arm, ARM_LENGTH, dark)

        # Body and head
        draw_line(0, HIP_Y, lean, SHOULDER_Y + 6, color, LINE_WIDTH + 1)
        draw_circle(lean, HEAD_Y, HEAD_RADIUS, color)
        draw_circle(lean + 5, HEAD_Y + 3, 2.5, (0.1, 0.1, 0.1))   # eye
        draw_accessory(self.accessory, lean, HEAD_Y, HEAD_RADIUS, (0.15, 0.15, 0.15)
                       if self.accessory != "crown" else color)

        # Front arm and leg on top
        self.draw_limb(HIP_Y, front_leg, LEG_LENGTH, color)
        self.draw_limb(SHOULDER_Y, front_arm, ARM_LENGTH, color)

        glPopMatrix()
