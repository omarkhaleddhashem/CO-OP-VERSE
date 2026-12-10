"""All on-screen text, per language. Use T("key") to get the current language's text."""
from settings import S

LANG_CODES = ["en", "fr", "es"]
LANG_NAMES = ["English", "Francais", "Espanol"]

STR = {
    "en": dict(title="CHICKEN INVADERS", load="Load Saved Game", new="New Game",
               how="How to Play", settings="Settings", back="Esc = Back",
               song="Song", volume="Volume", language="Language", look="Figure Look",
               p1="Player 1", p2="Player 2", move="Move", shoot="Shoot",
               score="Score", wave="Wave", gameover="GAME OVER", paused="PAUSED",
               nosave="No saved game found", loading="Loading...",
               goal="Shoot all the chickens and dodge the eggs!",
               resume="Resume", save="Save Game", tomenu="Quit to Menu",
               saved="Game saved!", enter="Press ENTER", final="Final score",
               looks=["Classic", "Neon", "Gold"]),
    "fr": dict(title="CHICKEN INVADERS", load="Charger la partie", new="Nouvelle partie",
               how="Comment jouer", settings="Parametres", back="Echap = Retour",
               song="Musique", volume="Volume", language="Langue", look="Apparence",
               p1="Joueur 1", p2="Joueur 2", move="Deplacer", shoot="Tirer",
               score="Score", wave="Vague", gameover="PARTIE TERMINEE", paused="PAUSE",
               nosave="Aucune sauvegarde", loading="Chargement...",
               goal="Tirez sur les poulets et evitez les oeufs !",
               resume="Reprendre", save="Sauvegarder", tomenu="Quitter vers le menu",
               saved="Partie sauvegardee !", enter="Appuyez sur ENTREE", final="Score final",
               looks=["Classique", "Neon", "Or"]),
    "es": dict(title="CHICKEN INVADERS", load="Cargar partida", new="Nueva partida",
               how="Como jugar", settings="Ajustes", back="Esc = Volver",
               song="Cancion", volume="Volumen", language="Idioma", look="Apariencia",
               p1="Jugador 1", p2="Jugador 2", move="Mover", shoot="Disparar",
               score="Puntos", wave="Oleada", gameover="FIN DEL JUEGO", paused="PAUSA",
               nosave="No hay partida guardada", loading="Cargando...",
               goal="Dispara a los pollos y esquiva los huevos!",
               resume="Continuar", save="Guardar partida", tomenu="Salir al menu",
               saved="Partida guardada!", enter="Pulsa ENTER", final="Puntuacion final",
               looks=["Clasico", "Neon", "Oro"]),
}


def T(key):
    return STR[LANG_CODES[S["lang"]]][key]
