"""Save and load the game (savegame.json): level, time, player positions, collected gems."""
import json
from .config import SAVE_PATH
from .levels import LEVELS


def save_game(game, progress_only=False):
    data = {"level": game.level_idx, "time": game.time}
    if not progress_only:
        data.update(p1=[game.fire.x, game.fire.y], p2=[game.water.x, game.water.y],
                    collected=[list(t) for t in sorted(game.collected)])
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f)
        game.has_save = True
        if not progress_only:
            game.say(game.L("saved"))
    except OSError:
        pass


def load_game(game):
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as f:
            d = json.load(f)
        idx = int(d["level"])
        if not 0 <= idx < len(LEVELS):
            raise ValueError
    except (OSError, ValueError, KeyError):
        game.has_save = False
        game.say(game.L("no_save"))
        return
    game.time = float(d.get("time", 0.0))
    game.start_level(idx, keep_time=True)
    if "p1" in d and "p2" in d:
        game.fire.x, game.fire.y = d["p1"]
        game.water.x, game.water.y = d["p2"]
        game.collected = {tuple(t) for t in d.get("collected", [])}
    game.set_state("play")
