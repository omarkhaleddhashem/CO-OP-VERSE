
# ==========================================
# MAPS.PY
# The three maps the players can choose from.
#
# Each map is a dictionary with:
#   name, description   -> shown on the map selection screen
#   colors              -> floor, walls, ground ... (the "theme")
#   obstacles           -> a function that builds the list of
#                          crates and barriers for that map
#
# Every layout is the same on both halves (turned 180 degrees around
# the center), so neither player has an advantage. The spawn pads at
# (-8, 0) and (8, 0) are always kept free.
#
# ==========================================

from GameComponents.Obstacles import Crate, Barrier


# ======================================
# MAP 1: CONCRETE YARD (the original arena)
# ======================================

def concrete_yard_obstacles():

    return [

        # Crate stack in the middle (two on the floor, one on top)
        Crate(-0.65, 0, 1.2),
        Crate(0.65, 0, 1.2, angle=8),
        Crate(0, 0, 1.1, angle=-12, z=1.2),

        # Single crates
        Crate(-4.5, 4.5, 1.2, angle=15),
        Crate(4.5, -4.5, 1.2, angle=15),
        Crate(-2.0, -5.0, 1.0),
        Crate(2.0, 5.0, 1.0),

        # Barriers protecting each spawn
        Barrier(-5.5, -1.8, 3.0, angle=90),
        Barrier(5.5, 1.8, 3.0, angle=90),

        # Barriers across the middle lanes
        Barrier(0, 4.2, 3.0),
        Barrier(0, -4.2, 3.0),

        # Barriers in the corners
        Barrier(-7.5, 5.0, 2.5, angle=45),
        Barrier(7.5, -5.0, 2.5, angle=45),
    ]


# ======================================
# MAP 2: DESERT OUTPOST (long barrier walls make lanes)
# ======================================

def desert_outpost_obstacles():

    return [

        # Cover right in front of each spawn
        Barrier(-5.8, 0, 2.0, angle=90),
        Barrier(5.8, 0, 2.0, angle=90),

        # Long walls that split the arena into lanes
        Barrier(-3.2, 3.0, 3.5, angle=90),
        Barrier(3.2, -3.0, 3.5, angle=90),
        Barrier(-3.2, -4.6, 2.5),
        Barrier(3.2, 4.6, 2.5),

        # Supply crates in the middle
        Crate(0, 0, 1.1, angle=45),
        Crate(0, 3.2, 1.2),
        Crate(0, -3.2, 1.2),

        # Crates in the corners
        Crate(-6.8, 4.6, 1.2, angle=10),
        Crate(6.8, -4.6, 1.2, angle=10),
        Crate(-6.8, -4.4, 1.0),
        Crate(6.8, 4.4, 1.0),
    ]


# ======================================
# MAP 3: FROZEN BASE (crate blocks and an X in the middle)
# ======================================

def frozen_base_obstacles():

    obstacles = [

        # Two barriers crossing in an X at the center
        Barrier(0, 0, 3.2, angle=45),
        Barrier(0, 0, 3.2, angle=-45),

        # Angled barriers next to each spawn
        Barrier(-6.0, 2.6, 2.0, angle=-30),
        Barrier(-6.0, -2.6, 2.0, angle=30),
        Barrier(6.0, 2.6, 2.0, angle=30),
        Barrier(6.0, -2.6, 2.0, angle=-30),

        # Single crates at the top and bottom middle
        Crate(0, 5.2, 1.0),
        Crate(0, -5.2, 1.0),
    ]

    # Four blocks of two crates, one in each quarter of the arena
    for block_x, block_y in ((-3.4, 4.0), (3.4, 4.0), (-3.4, -4.0), (3.4, -4.0)):
        obstacles.append(Crate(block_x - 0.62, block_y, 1.2))
        obstacles.append(Crate(block_x + 0.62, block_y, 1.2))

    return obstacles


# ==========================================
# ALL MAPS (the number is what the player picks: 1, 2 or 3)
# ==========================================

MAPS = {

    1: {
        "name": "CONCRETE YARD",
        "description": "BALANCED COVER",
        "ground_color": (0.30, 0.27, 0.20),
        "floor_color": (0.42, 0.43, 0.44),
        "floor_color_2": (0.38, 0.39, 0.40),
        "grout_color": (0.28, 0.29, 0.30),
        "wall_color": (0.72, 0.30, 0.12),
        "mortar_color": (0.45, 0.17, 0.07),
        "cap_color": (0.62, 0.60, 0.56),
        "obstacles": concrete_yard_obstacles,
    },

    2: {
        "name": "DESERT OUTPOST",
        "description": "LONG LANES",
        "ground_color": (0.62, 0.50, 0.32),
        "floor_color": (0.80, 0.68, 0.48),
        "floor_color_2": (0.75, 0.63, 0.43),
        "grout_color": (0.60, 0.48, 0.30),
        "wall_color": (0.78, 0.58, 0.34),
        "mortar_color": (0.55, 0.38, 0.20),
        "cap_color": (0.88, 0.80, 0.64),
        "obstacles": desert_outpost_obstacles,
    },

    3: {
        "name": "FROZEN BASE",
        "description": "CLOSE QUARTERS",
        "ground_color": (0.86, 0.90, 0.95),
        "floor_color": (0.72, 0.78, 0.85),
        "floor_color_2": (0.66, 0.73, 0.81),
        "grout_color": (0.52, 0.60, 0.70),
        "wall_color": (0.42, 0.48, 0.58),
        "mortar_color": (0.28, 0.32, 0.40),
        "cap_color": (0.92, 0.95, 0.98),
        "obstacles": frozen_base_obstacles,
    },
}
