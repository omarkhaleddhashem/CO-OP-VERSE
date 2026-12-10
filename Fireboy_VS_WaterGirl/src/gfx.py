"""Low-level OpenGL drawing helpers: rect, gradient, circle, triangle, rounded rect, text-as-texture."""
import math
import pygame as pg
from OpenGL.GL import *  # noqa
from .config import mix


def col(c, a=1.0):
    glColor4f(c[0] / 255.0, c[1] / 255.0, c[2] / 255.0, a)


def rect(x, y, w, h, c, a=1.0):
    col(c, a)
    glBegin(GL_QUADS)
    glVertex2f(x, y); glVertex2f(x + w, y); glVertex2f(x + w, y + h); glVertex2f(x, y + h)
    glEnd()


def vgrad(x, y, w, h, top, bottom, a=1.0):
    """Vertical gradient = different colour per vertex, OpenGL interpolates."""
    glBegin(GL_QUADS)
    col(top, a);    glVertex2f(x, y);     glVertex2f(x + w, y)
    col(bottom, a); glVertex2f(x + w, y + h); glVertex2f(x, y + h)
    glEnd()


_UNIT = [(math.cos(2 * math.pi * i / 24), math.sin(2 * math.pi * i / 24)) for i in range(25)]


def circle(cx, cy, r, c, a=1.0):
    col(c, a)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for ux, uy in _UNIT:
        glVertex2f(cx + ux * r, cy + uy * r)
    glEnd()


def tri(p1, p2, p3, c, a=1.0):
    col(c, a)
    glBegin(GL_TRIANGLES)
    glVertex2f(*p1); glVertex2f(*p2); glVertex2f(*p3)
    glEnd()


def poly(points, c, a=1.0):
    col(c, a)
    glBegin(GL_TRIANGLE_FAN)
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    glVertex2f(cx, cy)
    for p in points + [points[0]]:
        glVertex2f(*p)
    glEnd()


def rrect(x, y, w, h, r, c, a=1.0, c2=None):
    """Rounded rectangle (triangle fan). If c2 is given -> horizontal gradient c -> c2."""
    def vc(px):
        col(mix(c, c2, (px - x) / float(w)) if c2 else c, a)
    glBegin(GL_TRIANGLE_FAN)
    vc(x + w / 2.0); glVertex2f(x + w / 2.0, y + h / 2.0)
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                       (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for i in range(7):
            ang = math.radians(a0 + i * 15)
            px, py = cx + math.cos(ang) * r, cy + math.sin(ang) * r
            vc(px); glVertex2f(px, py)
    vc(x + w - r); glVertex2f(x + w - r, y)
    glEnd()


class TextCache:
    """Renders strings with pygame.font, uploads them as GL textures, caches them."""
    def __init__(self):
        self.fonts, self.tex = {}, {}

    def _font(self, size):
        if size not in self.fonts:
            self.fonts[size] = pg.font.Font(None, size)
        return self.fonts[size]

    def get(self, s, size):
        key = (s, size)
        if key in self.tex:
            return self.tex[key]
        if len(self.tex) > 400:
            glDeleteTextures([v[0] for v in self.tex.values()])
            self.tex.clear()
        surf = self._font(size).render(s, True, (255, 255, 255))
        w, h = surf.get_size()
        data = pg.image.tostring(surf, "RGBA", False)
        tid = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tid)
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, data)
        self.tex[key] = (tid, w, h)
        return self.tex[key]


TC = None  # created after the GL context exists


def _quad_tex(x, y, w, h):
    glBegin(GL_QUADS)
    glTexCoord2f(0, 0); glVertex2f(x, y)
    glTexCoord2f(1, 0); glVertex2f(x + w, y)
    glTexCoord2f(1, 1); glVertex2f(x + w, y + h)
    glTexCoord2f(0, 1); glVertex2f(x, y + h)
    glEnd()


def text(s, x, y, size=30, c=(255, 255, 255), align="center", a=1.0, shadow=True):
    """Draw text. (x, y) = anchor, y is the vertical centre of the line."""
    if not s:
        return 0
    tid, w, h = TC.get(s, size)
    if align == "center":
        x -= w / 2.0
    elif align == "right":
        x -= w
    y -= h / 2.0
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, tid)
    if shadow:
        col((0, 0, 0), a * 0.55)
        _quad_tex(x + 2, y + 2, w, h)
    col(c, a)
    _quad_tex(x, y, w, h)
    glDisable(GL_TEXTURE_2D)
    return w


def init_text():
    """Call once after the OpenGL context exists."""
    global TC
    TC = TextCache()
