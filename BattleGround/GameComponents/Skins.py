
# ==========================================
# SKINS.PY
# The tank skins (textures) the players can choose from.
#
# The skin images are light grey patterns (Assets/skins/*.png).
# OpenGL multiplies the texture by the current glColor (GL_MODULATE,
# the default), so the same camo becomes blue on Player 1 and red
# on Player 2. That keeps the two tanks easy to tell apart.
#
# ==========================================

import pygame
from OpenGL.GL import *
from pathlib import Path


# (name shown in the picker, image file or None for no texture)
SKINS = [
    ("STANDARD", None),
    ("WOODLAND CAMO", "woodland_camo.png"),
    ("DIGITAL CAMO", "digital_camo.png"),
    ("ARMOR PLATES", "armor_plates.png"),
    ("TIGER STRIPES", "tiger_stripes.png"),
]


# ======================================
# LOAD ALL SKIN TEXTURES
# Must be called after the OpenGL window exists.
# Returns a list with one texture id per skin (None for STANDARD,
# or for an image that is missing).
# ======================================

def load_skin_textures():

    project_folder = Path(__file__).resolve().parent.parent
    skin_folder = project_folder / "Assets" / "skins"

    textures = []

    for name, filename in SKINS:

        if filename is None:
            textures.append(None)
            continue

        path = skin_folder / filename

        if not path.exists():
            print(f"Skin texture not found: {path}")
            textures.append(None)
            continue

        textures.append(load_texture(path))

    return textures


# ======================================
# LOAD ONE IMAGE AS A REPEATING TEXTURE
# ======================================

def load_texture(path):

    image = pygame.image.load(str(path))
    width, height = image.get_size()
    data = pygame.image.tostring(image, "RGB", True)

    texture = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texture)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    # GL_REPEAT: texture coordinates above 1 repeat the image (tiling)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)

    glTexImage2D(
        GL_TEXTURE_2D, 0, GL_RGB,
        width, height, 0,
        GL_RGB, GL_UNSIGNED_BYTE, data
    )

    return texture
