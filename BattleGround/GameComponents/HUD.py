
# ==========================================
# HUD.PY  (Heads-Up Display)
# Everything drawn flat on top of the 3D arena:
#   - health bar and name for each player
#   - the score (rounds won) in the middle
#   - the game-over panel with the winner and restart keys
#
# Drawn in 2D pixel coordinates (setup_2d_projection in main.py).
# Text: pygame renders the words into an image ONCE, we turn the
# image into an OpenGL texture and draw it on a quad (no blit).
#
# ==========================================

import pygame
from OpenGL.GL import *
from pathlib import Path


class HUD:

    def __init__(self, screen_width=1280, screen_height=720):

        self.width = screen_width
        self.height = screen_height

        # Military style font (same as the title). If it is missing,
        # fall back to Arial so the game still runs.
        project_folder = Path(__file__).resolve().parent.parent
        self.font_path = project_folder / "Assets" / "fonts" / "BlackOpsOne-Regular.ttf"

        # Fonts and text textures are cached, so each text is
        # only turned into a texture the first time it is drawn
        self.fonts = {}
        self.textures = {}

        # Health bar size and position (pixels)
        self.bar_width = 320
        self.bar_height = 26
        self.bar_y = self.height - 70
        self.margin = 30


    # ======================================
    # GET A FONT OF A GIVEN SIZE
    # ======================================

    def get_font(self, size):

        if size not in self.fonts:

            if self.font_path.exists():
                self.fonts[size] = pygame.font.Font(str(self.font_path), size)
            else:
                self.fonts[size] = pygame.font.SysFont("Arial", size, bold=True)

        return self.fonts[size]


    # ======================================
    # DRAW A FILLED RECTANGLE (with transparency)
    # ======================================

    def draw_rectangle(self, x, y, width, height, color, alpha=1.0):

        glColor4f(color[0], color[1], color[2], alpha)

        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()


    # ======================================
    # DRAW A RECTANGLE OUTLINE
    # ======================================

    def draw_outline(self, x, y, width, height, color, line_width=2):

        glLineWidth(line_width)
        glColor3f(*color)

        glBegin(GL_LINE_LOOP)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()

        glLineWidth(1)


    # ======================================
    # DRAW TEXT
    # align: "left" (x is the left edge), "center" or "right"
    # color: 0-255 values, like pygame uses
    # ======================================

    def draw_text(self, text, x, y, size, color=(255, 255, 255), align="left"):

        key = (text, size, color)

        # Make the texture the first time this text is needed
        if key not in self.textures:

            surface = self.get_font(size).render(text, True, color)
            data = pygame.image.tostring(surface, "RGBA", True)

            texture = glGenTextures(1)
            glBindTexture(GL_TEXTURE_2D, texture)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
            glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

            glTexImage2D(
                GL_TEXTURE_2D, 0, GL_RGBA,
                surface.get_width(), surface.get_height(), 0,
                GL_RGBA, GL_UNSIGNED_BYTE, data
            )

            self.textures[key] = (texture, surface.get_width(), surface.get_height())

        texture, w, h = self.textures[key]

        # Move x depending on the alignment
        if align == "center":
            x = x - w / 2
        elif align == "right":
            x = x - w

        glEnable(GL_TEXTURE_2D)
        glColor4f(1, 1, 1, 1)
        glBindTexture(GL_TEXTURE_2D, texture)

        glBegin(GL_QUADS)
        glTexCoord2f(0, 0)
        glVertex2f(x, y)
        glTexCoord2f(1, 0)
        glVertex2f(x + w, y)
        glTexCoord2f(1, 1)
        glVertex2f(x + w, y + h)
        glTexCoord2f(0, 1)
        glVertex2f(x, y + h)
        glEnd()

        glDisable(GL_TEXTURE_2D)


    # ======================================
    # DRAW ONE HEALTH BAR
    # from_right = True makes the bar empty toward the left side
    # (used for Player 2 in the top-right corner)
    # ======================================

    def draw_health_bar(self, x, tank, from_right):

        y = self.bar_y
        w = self.bar_width
        h = self.bar_height

        # How full the bar is: 1.0 = full health, 0.0 = destroyed
        fraction = tank.health / tank.max_health
        fill_width = w * fraction

        # Dark background
        self.draw_rectangle(x - 4, y - 4, w + 8, h + 8, (0, 0, 0), 0.6)
        self.draw_rectangle(x, y, w, h, (0.15, 0.15, 0.17))

        # Colored part (tank color)
        if from_right:
            fill_x = x + w - fill_width
        else:
            fill_x = x

        self.draw_rectangle(fill_x, y, fill_width, h, tank.color)

        # Lighter strip on top of the fill (looks shiny)
        self.draw_rectangle(fill_x, y + h * 0.6, fill_width, h * 0.4, (1, 1, 1), 0.25)

        # Lines dividing the bar into 5 parts (one part = one hit)
        glColor4f(0, 0, 0, 0.7)
        glLineWidth(2)
        glBegin(GL_LINES)
        for i in range(1, 5):
            line_x = x + w * i / 5
            glVertex2f(line_x, y)
            glVertex2f(line_x, y + h)
        glEnd()
        glLineWidth(1)

        # Frame
        self.draw_outline(x, y, w, h, (0.9, 0.9, 0.9))


    # ======================================
    # ACTIVE POWER-UPS (with seconds left) under a health bar
    # ======================================

    def draw_powerups(self, tank, x, align):

        y = self.bar_y - 30
        texts = []

        if tank.rapid_timer > 0:
            seconds = tank.rapid_timer // 60 + 1
            texts.append(("2X FIRE %d" % seconds, (255, 210, 40)))

        if tank.shield_timer > 0:
            seconds = tank.shield_timer // 60 + 1
            texts.append(("SHIELD %d" % seconds, (90, 210, 255)))

        for text, color in texts:
            self.draw_text(text, x, y, 18, color, align=align)
            y -= 24


    # ======================================
    # DRAW THE HUD DURING THE GAME
    # ======================================

    def draw(self, player1, player2, scores):

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        left_x = self.margin
        right_x = self.width - self.margin - self.bar_width

        # Player names above the bars
        self.draw_text("PLAYER 1", left_x, self.bar_y + 34, 24, (90, 150, 255))
        self.draw_text("PLAYER 2", self.width - self.margin, self.bar_y + 34, 24,
                       (255, 90, 70), align="right")

        # Health bars
        self.draw_health_bar(left_x, player1, from_right=False)
        self.draw_health_bar(right_x, player2, from_right=True)

        # Active power-ups under each bar
        self.draw_powerups(player1, left_x, "left")
        self.draw_powerups(player2, self.width - self.margin, "right")

        # Score panel in the middle
        center = self.width / 2
        self.draw_rectangle(center - 90, self.height - 80, 180, 62, (0, 0, 0), 0.6)
        self.draw_outline(center - 90, self.height - 80, 180, 62, (1, 0.45, 0.1))

        self.draw_text(str(scores[1]), center - 45, self.height - 75, 44,
                       (90, 150, 255), align="center")
        self.draw_text(":", center, self.height - 75, 44, (255, 255, 255), align="center")
        self.draw_text(str(scores[2]), center + 45, self.height - 75, 44,
                       (255, 90, 70), align="center")

        # Small help text at the bottom
        self.draw_text("ESC: MAIN MENU", center, 12, 16, (200, 200, 200), align="center")

        glDisable(GL_BLEND)


    # ======================================
    # DRAW THE GAME-OVER PANEL
    # winner = 1 or 2
    # ======================================

    def draw_game_over(self, winner, scores):

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        center_x = self.width / 2
        center_y = self.height / 2

        if winner == 1:
            winner_color = (90, 150, 255)
            border = (0.35, 0.6, 1.0)
        else:
            winner_color = (255, 90, 70)
            border = (1.0, 0.35, 0.3)

        # Darken the whole screen
        self.draw_rectangle(0, 0, self.width, self.height, (0, 0, 0), 0.55)

        # Panel
        self.draw_rectangle(center_x - 330, center_y - 150, 660, 300, (0.08, 0.09, 0.11), 0.92)
        self.draw_outline(center_x - 330, center_y - 150, 660, 300, border, 4)

        # Texts
        self.draw_text("GAME OVER", center_x, center_y + 85, 34,
                       (255, 170, 60), align="center")

        self.draw_text("PLAYER %d WINS!" % winner, center_x, center_y + 5, 64,
                       winner_color, align="center")

        self.draw_text("SCORE  %d : %d" % (scores[1], scores[2]), center_x, center_y - 45, 28,
                       (230, 230, 230), align="center")

        self.draw_text("PRESS  R  TO PLAY AGAIN", center_x, center_y - 95, 22,
                       (255, 255, 255), align="center")

        self.draw_text("PRESS  ESC  FOR MAIN MENU", center_x, center_y - 130, 18,
                       (180, 180, 180), align="center")

        glDisable(GL_BLEND)
