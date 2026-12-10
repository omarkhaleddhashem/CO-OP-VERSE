"""Player class: movement, gravity, jumping and tile collision (axis by axis)."""
from .config import (TILE, SPEED, GRAVITY, JUMP, MAX_FALL, PW, PH)
from .physics import solid, tiles_in


class Player:
    def __init__(self, kind, col_, row):
        self.kind = kind
        self.x = col_ * TILE + (TILE - PW) / 2.0
        self.y = (row + 1) * TILE - PH
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.facing = 1
        self.walk = 0.0

    def rect(self):
        return (self.x, self.y, PW, PH)

    def update(self, dt, grid, left, right, jump):
        d = (1 if right else 0) - (1 if left else 0)
        self.vx = d * SPEED
        if d:
            self.facing = d
            self.walk += dt
        else:
            self.walk = 0.0
        jumped = False
        if jump and self.on_ground:
            self.vy = -JUMP
            self.on_ground = False
            jumped = True
        self.vy = min(self.vy + GRAVITY * dt, MAX_FALL)
        self._move(grid, self.vx * dt, 0)
        self._move(grid, 0, self.vy * dt)
        return jumped

    def _move(self, grid, dx, dy):
        if dx:
            self.x += dx
            for c, r in tiles_in(self.x, self.y, PW, PH):
                if solid(grid, c, r):
                    self.x = c * TILE - PW if dx > 0 else (c + 1) * TILE
        if dy:
            self.y += dy
            self.on_ground = False
            for c, r in tiles_in(self.x, self.y, PW, PH):
                if solid(grid, c, r):
                    if dy > 0:
                        self.y = r * TILE - PH
                        self.on_ground = True
                    else:
                        self.y = (r + 1) * TILE
                    self.vy = 0.0
