"""Starts a game as its own process, so every game keeps its own window, folder and venv."""
import os
import subprocess
import sys

from constants import LOG_DIR
from games import game_dir, entry_path


def find_python(folder):
    """The game's own venv Python if it has one (venv/.venv/env), else the portal's Python."""
    for venv in ("venv", ".venv", "env", ".env"):
        for rel in (("Scripts", "python.exe"), ("bin", "python"), ("bin", "python3")):
            p = os.path.join(folder, venv, *rel)
            if os.path.isfile(p):
                return p
    return sys.executable


class Launcher:
    def __init__(self):
        self.proc = None
        self.game = None
        self.stopped_by_user = False

    @property
    def running(self):
        return self.proc is not None

    def start(self, g, use_venv=True):
        """Returns None on success, or an error message."""
        folder = game_dir(g)
        try:
            os.makedirs(LOG_DIR, exist_ok=True)
            python = find_python(folder) if use_venv else sys.executable
            env = dict(os.environ)
            env["PYTHONUNBUFFERED"] = "1"
            for k in ("VIRTUAL_ENV", "PYTHONHOME", "PYTHONPATH"):
                env.pop(k, None)
            with open(os.path.join(LOG_DIR, g["id"] + ".log"), "wb") as log:
                log.write(("# %s\n# python: %s\n\n" % (entry_path(g), python)).encode("utf-8"))
                log.flush()
                self.proc = subprocess.Popen([python, g.get("entry", "main.py")], cwd=folder,
                                             stdout=log, stderr=subprocess.STDOUT, env=env)
        except Exception as e:           # python not found, folder missing, ...
            self.proc = None
            return str(e)
        self.game = g
        self.stopped_by_user = False
        return None

    def poll(self):
        """None while the game is running; otherwise its exit code (and the launcher resets)."""
        if self.proc is None:
            return 0
        code = self.proc.poll()
        if code is not None:
            self.proc = None
        return code

    def stop(self):
        if self.proc is not None:
            self.stopped_by_user = True
            try:
                self.proc.terminate()
                self.proc.wait(timeout=2)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
