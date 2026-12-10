"""All portal text in 4 languages. Use T("key") (and T("key", name=...) for {placeholders})."""
from settings import S

LANGS = ["English", "Français", "Español", "Deutsch"]

# order in every list: English, French, Spanish, German
W = {
    "title":      ["CO-OPVERSE", "UNIVERS PORTAIL", "UNIVERSO CO-OP", "CO-OP UNIVERSUM"],
    "all":        ["All Games", "Tous les jeux", "Todos los juegos", "Alle Spiele"],
    "favorites":  ["Favorites", "Favoris", "Favoritos", "Favoriten"],
    "settings":   ["Settings", "Paramètres", "Ajustes", "Einstellungen"],
    "back":       ["Back", "Retour", "Volver", "Zurück"],
    "play":       ["PLAY", "JOUER", "JUGAR", "SPIELEN"],
    "players2":   ["2 Players", "2 Joueurs", "2 Jugadores", "2 Spieler"],
    "sort_by":    ["Sort", "Tri", "Orden", "Sortierung"],
    "hint_home":  ["Arrows: move   Enter: play   F: favorite   Tab: filter   S: settings",
                   "Flèches : choisir   Entrée : jouer   F : favori   Tab : filtre   S : paramètres",
                   "Flechas: mover   Enter: jugar   F: favorito   Tab: filtro   S: ajustes",
                   "Pfeile: wählen   Enter: spielen   F: Favorit   Tab: Filter   S: Einstellungen"],
    "hint_set":   ["Up/Down: choose   Left/Right: change   Esc: back",
                   "Haut/Bas : choisir   Gauche/Droite : changer   Échap : retour",
                   "Arriba/Abajo: elegir   Izq./Der.: cambiar   Esc: volver",
                   "Hoch/Runter: wählen   Links/Rechts: ändern   Esc: zurück"],
    "plays_n":    ["Played {n}x", "Joué {n} fois", "Jugado {n} veces", "{n}x gespielt"],
    "missing":    ["Game folder not found", "Dossier du jeu introuvable",
                   "Carpeta del juego no encontrada", "Spielordner nicht gefunden"],
    "playing":    ["Playing {name}", "{name} en cours", "Jugando a {name}", "{name} läuft"],
    "running":    ["Close the game window to come back here.",
                   "Fermez la fenêtre du jeu pour revenir ici.",
                   "Cierra la ventana del juego para volver aquí.",
                   "Schließe das Spielfenster, um hierher zurückzukehren."],
    "stop_hint":  ["Press ESC to stop the game", "Appuyez sur Échap pour arrêter le jeu",
                   "Pulsa Esc para detener el juego", "ESC drücken, um das Spiel zu beenden"],
    "failed":     ["{name} could not start. See logs/{id}.log",
                   "{name} n'a pas pu démarrer. Voir logs/{id}.log",
                   "{name} no pudo iniciarse. Mira logs/{id}.log",
                   "{name} konnte nicht starten. Siehe logs/{id}.log"],
    "no_favs":    ["No favorites yet. Click the star on a game to add it.",
                   "Pas encore de favoris. Cliquez sur l'étoile d'un jeu.",
                   "Aún no hay favoritos. Pulsa la estrella de un juego.",
                   "Noch keine Favoriten. Klicke auf den Stern eines Spiels."],

    # ---- settings rows
    "o_language": ["Language", "Langue", "Idioma", "Sprache"],
    "o_music":    ["Music", "Musique", "Música", "Musik"],
    "o_volume":   ["Volume", "Volume", "Volumen", "Lautstärke"],
    "o_zoom":     ["Screen zoom", "Zoom de l'écran", "Zoom de pantalla", "Bildschirm-Zoom"],
    "o_bg":       ["Background color", "Couleur de fond", "Color de fondo", "Hintergrundfarbe"],
    "o_layout":   ["Games layout", "Disposition des jeux", "Diseño de juegos", "Spiele-Layout"],
    "o_card":     ["Card size", "Taille des cartes", "Tamaño de tarjetas", "Kartengröße"],
    "o_sort":     ["Sort games by", "Trier les jeux par", "Ordenar juegos por", "Spiele sortieren nach"],
    "o_animated": ["Animated background", "Fond animé", "Fondo animado", "Animierter Hintergrund"],
    "o_sounds":   ["Click sounds", "Sons de clic", "Sonidos de clic", "Klickgeräusche"],
    "o_full":     ["Fullscreen (F11)", "Plein écran (F11)", "Pantalla completa (F11)", "Vollbild (F11)"],
    "o_venv":     ["Run games with their own venv", "Jeux avec leur propre venv",
                   "Juegos con su propio venv", "Spiele mit eigenem venv"],
    "o_reset":    ["Reset favorites and play history", "Réinitialiser favoris et historique",
                   "Restablecer favoritos e historial", "Favoriten und Verlauf zurücksetzen"],
    "reset_ask":  ["Press Enter again to confirm", "Entrée pour confirmer",
                   "Pulsa Enter para confirmar", "Enter zum Bestätigen"],
    "reset_done": ["Done", "Fait", "Hecho", "Erledigt"],

    # ---- option values
    "off":        ["Off", "Désactivée", "Desactivada", "Aus"],
    "on":         ["On", "Activé", "Activado", "An"],
    "vertical":   ["Vertical scroll", "Défilement vertical", "Desplazamiento vertical", "Vertikal scrollen"],
    "horizontal": ["Horizontal scroll", "Défilement horizontal", "Desplazamiento horizontal", "Horizontal scrollen"],
    "small":      ["Small", "Petites", "Pequeñas", "Klein"],
    "medium":     ["Medium", "Moyennes", "Medianas", "Mittel"],
    "large":      ["Large", "Grandes", "Grandes", "Groß"],
    "sort_az":    ["Name (A-Z)", "Nom (A-Z)", "Nombre (A-Z)", "Name (A-Z)"],
    "sort_plays": ["Most played", "Les plus joués", "Más jugados", "Meistgespielt"],
    "sort_recent": ["Recently played", "Joués récemment", "Jugados recientemente", "Zuletzt gespielt"],
    "bg_midnight": ["Midnight", "Minuit", "Medianoche", "Mitternacht"],
    "bg_ocean":   ["Ocean", "Océan", "Océano", "Ozean"],
    "bg_forest":  ["Forest", "Forêt", "Bosque", "Wald"],
    "bg_sunset":  ["Sunset", "Coucher de soleil", "Atardecer", "Sonnenuntergang"],
    "bg_plum":    ["Plum", "Prune", "Ciruela", "Pflaume"],
    "bg_slate":   ["Slate", "Ardoise", "Pizarra", "Schiefer"],
    "bg_crimson": ["Crimson", "Carmin", "Carmesí", "Karmesin"],
    "bg_snow":    ["Snow (light)", "Neige (clair)", "Nieve (claro)", "Schnee (hell)"],

    # ---- one-line description of each game
    "tag_airhockey":    ["Score 5 goals before your rival", "Marquez 5 buts avant votre rival",
                         "Marca 5 goles antes que tu rival", "Erziele 5 Tore vor deinem Gegner"],
    "tag_stickman":     ["Punch, kick, win 2 rounds", "Frappez, donnez des coups de pied, gagnez 2 manches",
                         "Golpea, patea y gana 2 rondas", "Schlagen, treten, 2 Runden gewinnen"],
    "tag_battleground": ["3D tank duel with power-ups", "Duel de chars 3D avec bonus",
                         "Duelo de tanques 3D con potenciadores", "3D-Panzerduell mit Power-ups"],
    "tag_chicken":      ["Shoot the chickens, dodge the eggs", "Tirez sur les poulets, évitez les œufs",
                         "Dispara a los pollos, esquiva los huevos", "Schieß auf die Hühner, weich den Eiern aus"],
    "tag_fireboy":      ["Collect gems, reach both doors", "Ramassez les gemmes, atteignez les portes",
                         "Recoge gemas y llega a las puertas", "Sammle Edelsteine, erreiche die Türen"],
}

MUSIC_NAMES = ["Starlight", "Arcade", "Chill"]


def T(key, **kw):
    s = W[key][S["lang"]]
    return s.format(**kw) if kw else s
