"""Tile helpers: solid-tile test, tiles overlapped by a box, box overlap test."""
import math
from .config import TILE, COLS, ROWS


def solid(grid, c, r):
    if c < 0 or c >= COLS or r < 0 or r >= ROWS:
        return True
    return grid[r][c] == "#"


def tiles_in(x, y, w, h):
    c0, c1 = int(math.floor(x / TILE)), int(math.floor((x + w - 0.01) / TILE))
    r0, r1 = int(math.floor(y / TILE)), int(math.floor((y + h - 0.01) / TILE))
    return [(c, r) for r in range(r0, r1 + 1) for c in range(c0, c1 + 1)]


def overlap(a, b):
    return a[0] < b[0] + b[2] and a[0] + a[2] > b[0] and a[1] < b[1] + b[3] and a[1] + a[3] > b[1]
