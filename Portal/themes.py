"""Background colour themes. The whole portal (cards, text, accents) adapts to the chosen one."""


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


# key, top colour, bottom colour, text colour, accent colour
THEMES = [
    dict(key="bg_midnight", top=(14, 16, 48),   bottom=(34, 22, 88),    text=(255, 255, 255), accent=(255, 200, 60)),
    dict(key="bg_ocean",    top=(6, 50, 90),    bottom=(10, 120, 160),  text=(255, 255, 255), accent=(130, 235, 255)),
    dict(key="bg_forest",   top=(10, 50, 30),   bottom=(34, 110, 64),   text=(255, 255, 255), accent=(200, 255, 120)),
    dict(key="bg_sunset",   top=(90, 30, 80),   bottom=(225, 105, 60),  text=(255, 255, 255), accent=(255, 225, 120)),
    dict(key="bg_plum",     top=(45, 15, 70),   bottom=(115, 42, 135),  text=(255, 255, 255), accent=(255, 160, 235)),
    dict(key="bg_slate",    top=(32, 38, 48),   bottom=(66, 76, 92),    text=(255, 255, 255), accent=(120, 200, 255)),
    dict(key="bg_crimson",  top=(58, 10, 20),   bottom=(135, 28, 44),   text=(255, 255, 255), accent=(255, 195, 125)),
    dict(key="bg_snow",     top=(238, 244, 252), bottom=(190, 210, 236), text=(25, 35, 62),   accent=(225, 85, 40)),
]


def get_theme(index):
    t = dict(THEMES[index % len(THEMES)])
    t["card"] = mix(t["bottom"], t["text"], 0.13)
    t["panel"] = mix(t["top"], t["text"], 0.10)
    t["sub"] = mix(t["text"], t["bottom"], 0.38)      # muted text
    t["btn"] = mix(t["bottom"], t["text"], 0.18)
    t["btn_hi"] = mix(t["bottom"], t["text"], 0.30)
    return t
