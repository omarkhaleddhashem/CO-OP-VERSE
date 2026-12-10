
# ==========================================
# COLLISION.PY
# Simple 2D collision tests, done on the floor (x, y only).
#
# Tanks are treated as CIRCLES.
# Obstacles (crates, barriers) are RECTANGLES that can be rotated.
# Tank vs tank and bullet vs tank use circle vs circle.
#
# ==========================================

import math


# ======================================
# CIRCLE vs CIRCLE
# Two circles touch when the distance between their centers
# is smaller than the two radii added together.
# ======================================

def circle_hits_circle(x1, y1, radius1, x2, y2, radius2):

    dx = x1 - x2
    dy = y1 - y2

    distance = math.sqrt(dx * dx + dy * dy)

    return distance < radius1 + radius2


# ======================================
# CIRCLE vs ROTATED RECTANGLE
#
# (cx, cy, radius)          -> the circle (the tank)
# (rx, ry)                  -> center of the rectangle
# half_width, half_depth    -> half of its size along its own x and y
# angle                     -> how much the rectangle is rotated (degrees)
#
# Idea:
# 1) Turn the circle center "backwards" by the rectangle angle,
#    so the rectangle looks straight (not rotated).
# 2) Find the point of the rectangle closest to the circle center
#    (clamp the center inside the rectangle).
# 3) If that closest point is closer than the radius -> collision.
# ======================================

def circle_hits_rectangle(cx, cy, radius, rx, ry, half_width, half_depth, angle):

    # 1) Circle center relative to the rectangle center
    dx = cx - rx
    dy = cy - ry

    # Rotate by -angle (undo the rectangle rotation)
    a = math.radians(-angle)
    local_x = dx * math.cos(a) - dy * math.sin(a)
    local_y = dx * math.sin(a) + dy * math.cos(a)

    # 2) Closest point of the rectangle to the circle center
    closest_x = max(-half_width, min(half_width, local_x))
    closest_y = max(-half_depth, min(half_depth, local_y))

    # 3) Distance from the circle center to that point
    dist_x = local_x - closest_x
    dist_y = local_y - closest_y

    return dist_x * dist_x + dist_y * dist_y < radius * radius
