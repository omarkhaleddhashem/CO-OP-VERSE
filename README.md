# CO-OP-VERSE

A collection of five 2D games brought together in one place through a central game portal. Built with Python, the project brings several game experiences into a single desktop collection.

## Games

CO-OP-VERSE currently includes:

| Game | Folder |
|---|---|
| Air Hockey | `Air Hockey/` |
| BattleGround | `BattleGround/` |
| Chicken Invaders | `Chicken Invaders/` |
| Fireboy VS WaterGirl | `Fireboy_VS_WaterGirl/` |
| Stickman Fight | `Stickman Fight/` |

The `Portal/` folder contains the central launcher/interface for the collection.

## Project Structure

```text
CO-OP-VERSE/
├── Portal/
├── Air Hockey/
├── BattleGround/
├── Chicken Invaders/
├── Fireboy_VS_WaterGirl/
├── Stickman Fight/
└── .gitignore
```

Each game keeps its own source files and supporting assets, such as images, audio, fonts, settings, and game components.

## Requirements

- Python 3
- The Python packages required by the individual game you want to run

Some games may use different libraries. Install the dependencies required by that game's source code before launching it. A shared `requirements.txt` is not currently included in this repository.

## How to Run

1. Clone or download this repository.
2. Open the project folder in VS Code or a terminal.
3. Make sure the required Python packages for the selected game are installed.
4. Run the relevant entry-point file from its game folder.

For example, to start the portal:

```bash
cd Portal
python main.py
```

To start an individual game, open its folder and run its `main.py` file:

```bash
cd "Air Hockey"
python main.py
```

The other game folders also contain a `main.py` entry point. Run it from that game's folder so relative asset paths resolve correctly.

## Notes

- Keep each game's asset folders in place; the games may load images, music, and sound effects from them.
- Save files and settings may be created or updated while playing.
- If a game does not start, check its imports and install any missing Python packages.

## Technologies

- Python
- Pygame and other game-specific Python libraries

## Repository

[CO-OP-VERSE on GitHub](https://github.com/omarkhaleddhashem/CO-OP-VERSE)
