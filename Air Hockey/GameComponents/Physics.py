# ==========================================
# PHYSICS.PY
# What happens when a mallet touches the puck.
#
# Two circles touch when the distance between their centres is
# smaller than the sum of their radii. Then we:
#   1. push the puck out so they no longer overlap
#   2. bounce the puck away from the mallet's centre
#   3. add the mallet's own movement, so a moving mallet hits harder
# ==========================================

import math
from GameComponents import Mallet, Puck

HIT_BOOST = 1.5           # small extra kick so the puck never just sticks


def mallet_hits_puck(mallet, puck):
    # Returns True if the puck was really hit (used for the "clack" sound)
    dx = puck.x - mallet.x
    dy = puck.y - mallet.y
    distance = math.hypot(dx, dy)
    touch = Mallet.RADIUS + Puck.RADIUS
    if distance >= touch or distance == 0:
        return False

    # Direction from the mallet to the puck (length 1)
    nx, ny = dx / distance, dy / distance

    # 1. Push the puck out to the edge of the mallet
    puck.x = mallet.x + nx * touch
    puck.y = mallet.y + ny * touch

    # 2 + 3. Bounce: speed of the puck compared to the mallet, mirrored on the
    # line between the centres, then add the mallet's speed back
    rel_vx = puck.vx - mallet.vx
    rel_vy = puck.vy - mallet.vy
    along = rel_vx * nx + rel_vy * ny          # how fast they are moving together
    if along < 0:
        rel_vx -= 2 * along * nx
        rel_vy -= 2 * along * ny
    puck.vx = mallet.vx + rel_vx + nx * HIT_BOOST
    puck.vy = mallet.vy + rel_vy + ny * HIT_BOOST
    puck.limit_speed()
    return along < -1
