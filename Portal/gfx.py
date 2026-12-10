"""OpenGL 2D drawing helpers. Coordinates are 'logical' pixels (y points down).
The screen zoom setting just changes how many logical pixels fit in the window."""
import math

import pygame
from OpenGL.GL import *

VIEW = dict(zoom=1.0, w=1100, h=700)
_fonts = {}
_tex = {}


# ------------------------------------------------------------------ view
def setup_view(win_w, win_h, zoom):
    VIEW.update(zoom=zoom, w=win_w, h=win_h)
    glViewport(0, 0, win_w, win_h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, win_w / zoom, win_h / zoom, 0, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


def logical_size():
    return VIEW["w"] / VIEW["zoom"], VIEW["h"] / VIEW["zoom"]


def init_gl():
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glEnable(GL_LINE_SMOOTH)


def clip(x, y, w, h):
    z = VIEW["zoom"]
    glEnable(GL_SCISSOR_TEST)
    glScissor(max(0, int(x * z)), max(0, int(VIEW["h"] - (y + h) * z)), max(0, int(w * z)), max(0, int(h * z)))


def unclip():
    glDisable(GL_SCISSOR_TEST)


# ------------------------------------------------------------------ shapes
def col(c, a=1.0):
    glColor4f(c[0] / 255, c[1] / 255, c[2] / 255, a)


def rect(x, y, w, h, c, a=1.0):
    col(c, a)
    glBegin(GL_QUADS)
    glVertex2f(x, y); glVertex2f(x + w, y); glVertex2f(x + w, y + h); glVertex2f(x, y + h)
    glEnd()


def vgrad(x, y, w, h, top, bottom, a=1.0):
    glBegin(GL_QUADS)
    col(top, a); glVertex2f(x, y); glVertex2f(x + w, y)
    col(bottom, a); glVertex2f(x + w, y + h); glVertex2f(x, y + h)
    glEnd()


def _rr_points(x, y, w, h, r, seg=6):
    r = max(0, min(r, w / 2, h / 2))
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                       (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def rrect(x, y, w, h, r, c, a=1.0):
    col(c, a)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x + w / 2, y + h / 2)
    pts = _rr_points(x, y, w, h, r)
    for p in pts + [pts[0]]:
        glVertex2f(*p)
    glEnd()


def rrect_line(x, y, w, h, r, c, lw=2.0, a=1.0):
    col(c, a)
    glLineWidth(lw)
    glBegin(GL_LINE_LOOP)
    for p in _rr_points(x, y, w, h, r):
        glVertex2f(*p)
    glEnd()


def ellipse(cx, cy, rx, ry, c, a=1.0, seg=28):
    col(c, a)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(seg + 1):
        t = 2 * math.pi * i / seg
        glVertex2f(cx + rx * math.cos(t), cy + ry * math.sin(t))
    glEnd()


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def ring(cx, cy, r, c, lw=2.0, a=1.0, seg=32):
    col(c, a)
    glLineWidth(lw)
    glBegin(GL_LINE_LOOP)
    for i in range(seg):
        t = 2 * math.pi * i / seg
        glVertex2f(cx + r * math.cos(t), cy + r * math.sin(t))
    glEnd()


def tri(p1, p2, p3, c, a=1.0):
    col(c, a)
    glBegin(GL_TRIANGLES)
    glVertex2f(*p1); glVertex2f(*p2); glVertex2f(*p3)
    glEnd()


def line(x1, y1, x2, y2, c, lw=2.0, a=1.0):
    col(c, a)
    glLineWidth(lw)
    glBegin(GL_LINES)
    glVertex2f(x1, y1); glVertex2f(x2, y2)
    glEnd()


def star(cx, cy, r, c, a=1.0):
    col(c, a)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(11):
        rr = r if i % 2 == 0 else r * 0.45
        t = -math.pi / 2 + math.pi * i / 5
        glVertex2f(cx + rr * math.cos(t), cy + rr * math.sin(t))
    glEnd()


# ------------------------------------------------------------------ text
def _font(px, bold):
    key = (px, bold)
    if key not in _fonts:
        f = pygame.font.Font(None, px)
        f.set_bold(bold)
        _fonts[key] = f
    return _fonts[key]


def text_width(s, size, bold=False):
    z = VIEW["zoom"]
    return _font(max(6, int(size * z)), bold).size(s)[0] / z


def fit(s, size, max_w, bold=False):
    """Shorten s with '...' so it is at most max_w wide."""
    if text_width(s, size, bold) <= max_w:
        return s
    while len(s) > 1 and text_width(s + "...", size, bold) > max_w:
        s = s[:-1]
    return s + "..."


def text(s, size, x, y, c=(255, 255, 255), anchor="c", a=1.0, bold=False):
    """Draw text. anchor: 'c' centre, 'l' left edge at x, 'r' right edge at x. y = vertical centre."""
    if not s:
        return
    z = VIEW["zoom"]
    px = max(6, int(size * z))
    key = (s, px, bold)
    if key not in _tex:
        if len(_tex) > 500:
            reset_textures()
        surf = _font(px, bold).render(s, True, (255, 255, 255))
        w, h = surf.get_size()
        tid = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tid)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE,
                     pygame.image.tostring(surf, "RGBA", False))
        _tex[key] = (tid, w, h)
    tid, w, h = _tex[key]
    lw, lh = w / z, h / z
    if anchor == "c":
        x -= lw / 2
    elif anchor == "r":
        x -= lw
    y -= lh / 2
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tid)
    col(c, a)
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + lw, y)
    glTexCoord2f(1, 1); glVertex2f(x + lw, y + lh)
    glTexCoord2f(0, 1); glVertex2f(x, y + lh)
    glEnd()
    glDisable(GL_TEXTURE_2D)


def reset_textures():
    """Forget every cached text texture (needed after the window/GL context is recreated)."""
    for tid, _, _ in _tex.values():
        try:
            glDeleteTextures([tid])
        except Exception:
            pass
    _tex.clear()
