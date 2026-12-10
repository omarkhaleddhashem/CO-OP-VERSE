# ==========================================
# PUCK.PY
# The puck: slides with a little friction, bounces off the walls,
# and tells us when it went into a goal.
# ==========================================

import math
from GameComponents.Drawing import draw_circle
from GameComponents import Table

RADIUS = 16
FRICTION = 0.992          # speed is multiplied by this every frame
MAX_SPEED = 16
WALL_BOUNCE = 0.9         # loses a bit of speed on each wall hit
TRAIL_LENGTH = 8          # how many old positions we remember for the trail


class Puck:

    def __init__(self):
        self.reset(Table.CENTER_X)

    def reset(self, x):
        # Put the puck still on the centre line height at position x
        self.x = x
        self.y = Table.CENTER_Y
        self.vx = 0
        self.vy = 0
        self.trail = []

    def speed(self):
        return math.hypot(self.vx, self.vy)

    def limit_speed(self):
        s = self.speed()
        if s > MAX_SPEED:
            self.vx *= MAX_SPEED / s
            self.vy *= MAX_SPEED / s

    # ======================================
    # UPDATE (once per frame)
    # Returns: "wall" if it bounced, 1 / 2 if that player scored, None otherwise.
    # ======================================

    def update(self):
        self.trail.append((self.x, self.y))
        self.trail = self.trail[-TRAIL_LENGTH:]

        self.x += self.vx
        self.y += self.vy
        self.vx *= FRICTION
        self.vy *= FRICTION
        event = None

        # Top and bottom walls
        if self.y < Table.BOTTOM + RADIUS:
            self.y = Table.BOTTOM + RADIUS
            self.vy = abs(self.vy) * WALL_BOUNCE
            event = "wall"
        elif self.y > Table.TOP - RADIUS:
            self.y = Table.TOP - RADIUS
            self.vy = -abs(self.vy) * WALL_BOUNCE
            event = "wall"

        # Left and right walls - unless the puck is in front of the goal mouth
        in_goal_mouth = Table.GOAL_BOTTOM + RADIUS < self.y < Table.GOAL_TOP - RADIUS
        if self.x < Table.LEFT + RADIUS and not in_goal_mouth:
            self.x = Table.LEFT + RADIUS
            self.vx = abs(self.vx) * WALL_BOUNCE
            event = "wall"
        elif self.x > Table.RIGHT - RADIUS and not in_goal_mouth:
            self.x = Table.RIGHT - RADIUS
            self.vx = -abs(self.vx) * WALL_BOUNCE
            event = "wall"

        # Fully past the goal line = GOAL
        if self.x < Table.LEFT - RADIUS:
            return 2          # went into player 1's goal -> player 2 scores
        if self.x > Table.RIGHT + RADIUS:
            return 1
        return event

    # ======================================
    # DRAW
    # ======================================

    def draw(self):
        # Fading trail behind a fast puck (older = smaller and more see-through)
        if self.speed() > 4:
            for i, (tx, ty) in enumerate(self.trail):
                part = (i + 1) / len(self.trail)
                draw_circle(tx, ty, RADIUS * part, (0.4, 0.4, 0.5), alpha=0.25 * part)

        draw_circle(self.x + 3, self.y - 3, RADIUS, (0, 0, 0), alpha=0.3)     # shadow
        draw_circle(self.x, self.y, RADIUS, (0.1, 0.1, 0.12))                  # body
        draw_circle(self.x, self.y, RADIUS * 0.7, (0.25, 0.25, 0.3), filled=False)
        draw_circle(self.x - 4, self.y + 4, RADIUS * 0.25, (0.5, 0.5, 0.55))  # shine
