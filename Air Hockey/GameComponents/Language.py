# ==========================================
# LANGUAGE.PY
# Every word the player sees, in each language.
# Screens never write text directly; they call text(settings, "key").
#
# Note: GLUT's bitmap fonts only have plain English letters,
# so the words are written without accents.
# ==========================================

LANGUAGES = ["English", "Francais", "Espanol", "Deutsch"]

WORDS = {
    "title":        ["AIR HOCKEY", "AIR HOCKEY", "AIR HOCKEY", "AIR HOCKEY"],
    "loading":      ["Loading...", "Chargement...", "Cargando...", "Laden..."],
    "new_game":     ["New Game", "Nouvelle partie", "Nuevo juego", "Neues Spiel"],
    "how_to_play":  ["How to Play", "Comment jouer", "Como jugar", "Anleitung"],
    "settings":     ["Settings", "Parametres", "Ajustes", "Einstellungen"],
    "exit":         ["Exit", "Quitter", "Salir", "Beenden"],
    "menu_hint":    ["UP / DOWN to choose, ENTER to select (or click)",
                     "HAUT / BAS pour choisir, ENTREE pour valider",
                     "ARRIBA / ABAJO para elegir, ENTER para aceptar",
                     "HOCH / RUNTER waehlen, ENTER bestaetigen"],
    "back_hint":    ["ESC - Back", "ECHAP - Retour", "ESC - Volver", "ESC - Zurueck"],
    "player1":      ["PLAYER 1", "JOUEUR 1", "JUGADOR 1", "SPIELER 1"],
    "player2":      ["PLAYER 2", "JOUEUR 2", "JUGADOR 2", "SPIELER 2"],
    "up":           ["Move up", "Haut", "Arriba", "Hoch"],
    "down":         ["Move down", "Bas", "Abajo", "Runter"],
    "left":         ["Move left", "Gauche", "Izquierda", "Links"],
    "right":        ["Move right", "Droite", "Derecha", "Rechts"],
    "rule1":        ["Hit the puck with your mallet into the other goal.",
                     "Frappez le palet dans le but adverse.",
                     "Golpea el disco hacia la porteria rival.",
                     "Schiesse den Puck ins gegnerische Tor."],
    "rule2":        ["You can only move in your own half of the table.",
                     "Chaque joueur reste dans sa moitie de la table.",
                     "Solo puedes moverte en tu mitad de la mesa.",
                     "Du darfst nur in deiner Tischhaelfte spielen."],
    "rule3":        ["First to 5 goals wins the match!",
                     "Le premier a 5 buts gagne le match !",
                     "El primero en marcar 5 goles gana!",
                     "Wer zuerst 5 Tore schiesst, gewinnt!"],
    "song":         ["Song", "Musique", "Cancion", "Lied"],
    "volume":       ["Volume", "Volume", "Volumen", "Lautstaerke"],
    "language":     ["Language", "Langue", "Idioma", "Sprache"],
    "p1_color":     ["Player 1 colour", "Couleur joueur 1", "Color jugador 1", "Farbe Spieler 1"],
    "p1_style":     ["Player 1 look", "Style joueur 1", "Estilo jugador 1", "Stil Spieler 1"],
    "p2_color":     ["Player 2 colour", "Couleur joueur 2", "Color jugador 2", "Farbe Spieler 2"],
    "p2_style":     ["Player 2 look", "Style joueur 2", "Estilo jugador 2", "Stil Spieler 2"],
    "settings_hint": ["UP / DOWN to choose, LEFT / RIGHT to change",
                      "HAUT / BAS pour choisir, GAUCHE / DROITE pour changer",
                      "ARRIBA / ABAJO elegir, IZQ / DER cambiar",
                      "HOCH / RUNTER waehlen, LINKS / RECHTS aendern"],
    # colours
    "blue":   ["Blue", "Bleu", "Azul", "Blau"],
    "red":    ["Red", "Rouge", "Rojo", "Rot"],
    "green":  ["Green", "Vert", "Verde", "Gruen"],
    "yellow": ["Yellow", "Jaune", "Amarillo", "Gelb"],
    "purple": ["Purple", "Violet", "Morado", "Lila"],
    "white":  ["White", "Blanc", "Blanco", "Weiss"],
    # mallet styles
    "classic": ["Classic", "Classique", "Clasico", "Klassisch"],
    "ring":    ["Ring", "Anneau", "Anillo", "Ring"],
    "star":    ["Star", "Etoile", "Estrella", "Stern"],
    "target":  ["Target", "Cible", "Diana", "Zielscheibe"],
    # match
    "get_ready":  ["GET READY", "PRETS ?", "LISTOS", "BEREIT"],
    "go":         ["GO!", "PARTEZ !", "YA!", "LOS!"],
    "goal":       ["GOAL!", "BUT !", "GOL!", "TOR!"],
    "scores":     ["scores", "marque", "marca", "trifft"],
    "wins_match": ["WINS THE MATCH!", "GAGNE LE MATCH !", "GANA EL PARTIDO!", "GEWINNT DAS SPIEL!"],
    "end_hint":   ["ENTER - Rematch     ESC - Menu", "ENTREE - Revanche     ECHAP - Menu",
                   "ENTER - Revancha     ESC - Menu", "ENTER - Revanche     ESC - Menue"],
    "pause_hint": ["ESC - Menu", "ECHAP - Menu", "ESC - Menu", "ESC - Menue"],
}


def text(settings, key):
    # Pick the word for the language chosen in Settings
    return WORDS[key][settings.language]
