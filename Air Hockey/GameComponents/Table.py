# ==========================================
# TABLE.PY
# The size of the air hockey table, where the goals are,
# and how the table is drawn (texture + lines + rails).
#
# Player 1 defends the LEFT goal, player 2 defends the RIGHT goal.
# ==========================================

from GameComponents.Drawing import draw_rect, draw_circle, draw_line, draw_arc, draw_textured_rect

# Playing area (pixels). The scoreboard sits above it.
LEFT, RIGHT = 50, 750
BOTTOM, TOP = 40, 480
CENTER_X = (LEFT + RIGHT) / 2          # 400
CENTER_Y = (BOTTOM + TOP) / 2          # 260

GOAL_HALF = 75                          # goal mouth is 150 px tall
GOAL_BOTTOM = CENTER_Y - GOAL_HALF
GOAL_TOP = CENTER_Y + GOAL_HALF

RAIL = 14                               # thickness of the wall around the table
RAIL_COLOR = (0.18, 0.2, 0.28)
GOAL_DEPTH = 12                         # the goal sticks out a little behind the rail
POST_COLOR = (0.95, 0.95, 0.95)
LINE_RED = (0.9, 0.25, 0.25)
LINE_BLUE = (0.3, 0.45, 0.9)


def draw_table(texture, flash_side=0, flash_color=(1, 1, 1)):
    # flash_side: 1 = light up the left goal, 2 = the right goal (after a goal)

    # 1. Rails: one big dark rectangle behind the table
    draw_rect(LEFT - RAIL, BOTTOM - RAIL, RIGHT - LEFT + RAIL * 2, TOP - BOTTOM + RAIL * 2, RAIL_COLOR)

    # 2. Ice surface with air holes (Lab 7 texture)
    draw_textured_rect(texture, LEFT, BOTTOM, RIGHT - LEFT, TOP - BOTTOM)

    # 3. Markings
    draw_line(CENTER_X, BOTTOM, CENTER_X, TOP, LINE_RED, 4)              # centre line
    draw_circle(CENTER_X, CENTER_Y, 60, LINE_RED, filled=False)           # centre circle
    draw_circle(CENTER_X, CENTER_Y, 6, LINE_RED)                          # centre spot
    draw_arc(LEFT, CENTER_Y, 95, -90, 90, LINE_BLUE)                      # left goal crease
    draw_arc(RIGHT, CENTER_Y, 95, 90, 270, LINE_BLUE)                     # right goal crease

    # 4. Goals: dark holes cut in the left and right rails, with white posts
    left_color = flash_color if flash_side == 1 else (0.02, 0.02, 0.05)
    right_color = flash_color if flash_side == 2 else (0.02, 0.02, 0.05)
    depth = RAIL + GOAL_DEPTH
    draw_rect(LEFT - depth, GOAL_BOTTOM, depth, GOAL_HALF * 2, left_color)
    draw_rect(RIGHT, GOAL_BOTTOM, depth, GOAL_HALF * 2, right_color)
    for x in (LEFT - depth, RIGHT):
        draw_rect(x, GOAL_BOTTOM - 5, depth, 5, POST_COLOR)    # bottom post
        draw_rect(x, GOAL_TOP, depth, 5, POST_COLOR)           # top post
