"""Tile maps for the 3 levels. Legend: # wall, L lava, W water, G goo, r/b gems, F/A doors, 1/2 spawns."""
from .config import COLS, ROWS


def _blank():
    g = [["."] * COLS for _ in range(ROWS)]
    for c in range(COLS):
        g[0][c] = g[ROWS - 1][c] = g[ROWS - 2][c] = "#"
    for r in range(ROWS):
        g[r][0] = g[r][COLS - 1] = "#"
    return g


def _put(g, row, c0, c1, ch="#"):
    for c in range(c0, c1 + 1):
        g[row][c] = ch


# legend:  # wall   L lava   W water   G goo   r red gem   b blue gem
#          F fire door   A water door   1 / 2 spawn of Fireboy / Watergirl
def level_1():
    g = _blank()
    _put(g, 14, 5, 6, "L"); _put(g, 14, 9, 10, "W"); _put(g, 14, 16, 17, "G")
    _put(g, 12, 12, 15); _put(g, 10, 17, 19); _put(g, 8, 21, 22)
    for r, c, ch in [(13, 5, "r"), (13, 10, "b"), (11, 13, "r"), (11, 14, "b"), (9, 18, "r"), (9, 19, "b")]:
        g[r][c] = ch
    g[13][1], g[13][2] = "1", "2"
    g[7][21], g[7][22] = "F", "A"
    return g


def level_2():
    g = _blank()
    _put(g, 14, 4, 5, "G")
    _put(g, 12, 8, 16); _put(g, 13, 8, 16)
    _put(g, 12, 10, 11, "L"); _put(g, 12, 14, 14, "W")
    _put(g, 10, 18, 22); _put(g, 11, 18, 22); _put(g, 10, 19, 20, "G")
    _put(g, 8, 12, 16)
    _put(g, 6, 5, 10)
    for r, c, ch in [(11, 10, "r"), (11, 14, "b"), (9, 19, "r"), (9, 20, "b"), (7, 13, "r"), (7, 15, "b")]:
        g[r][c] = ch
    g[13][1], g[13][2] = "1", "2"
    g[5][6], g[5][7] = "F", "A"
    return g


def level_3():
    g = _blank()
    _put(g, 14, 5, 6, "G"); _put(g, 14, 10, 11, "L"); _put(g, 14, 14, 15, "W")
    _put(g, 12, 17, 20)
    _put(g, 10, 21, 22); _put(g, 11, 21, 22)
    _put(g, 8, 15, 19); _put(g, 9, 15, 19); _put(g, 8, 17, 17, "W")
    _put(g, 6, 9, 13); _put(g, 7, 9, 13); _put(g, 6, 11, 11, "L")
    _put(g, 4, 3, 7); _put(g, 5, 3, 7); _put(g, 4, 5, 5, "G")
    for r, c, ch in [(13, 10, "r"), (13, 14, "b"), (7, 17, "b"), (5, 11, "r"), (3, 5, "r"), (3, 6, "b")]:
        g[r][c] = ch
    g[13][1], g[13][2] = "1", "2"
    g[3][3], g[3][4] = "F", "A"
    return g


LEVELS = [level_1, level_2, level_3]
