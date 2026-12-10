#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FIREBOY & WATERGIRL  -  Computer Graphics project
==================================================
Python + PyOpenGL (fixed-function pipeline).  pygame is used ONLY for the
window, keyboard/mouse events, fonts (text -> texture) and audio.
Everything you see on screen is drawn with raw OpenGL calls.

Graphics concepts used (good for your report / presentation):
  * 2D orthographic projection  (glOrtho, y axis pointing down)
  * Primitives: GL_QUADS, GL_TRIANGLES, GL_TRIANGLE_FAN, GL_TRIANGLE_STRIP, GL_POINTS
  * Per-vertex colours  -> gradients
  * Modelview transforms (glPushMatrix / glTranslatef / glScalef) for the characters
  * Alpha blending (transparency, overlays, glow, particles)
  * Texture mapping  (text is rendered to a texture and drawn on a quad)
  * Display lists    (the static level geometry is compiled once)
  * Animation        (time-based sine waves: lava/water waves, flames, bobbing)

Controls
  Player 1 (Fireboy)   : W / A / D
  Player 2 (Watergirl) : UP / LEFT / RIGHT arrows
  ESC = pause, R = restart level, ENTER/SPACE = select in menus
"""
import sys

from src.core import Game


def main():
    try:
        Game().run()
    except KeyboardInterrupt:
        pass
    sys.exit(0)


if __name__ == "__main__":
    main()
