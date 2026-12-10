==========================================
AIR HOCKEY
A 2-player air hockey game (Computer Graphics project)
Made with Python + Pygame + PyOpenGL (same as the course labs)
==========================================

HOW TO RUN
    pip install pygame PyOpenGL
    python main.py

TEAM MEMBERS
    - (name 1)
    - (name 2)
    - (name 3)
    - (name 4)

CONTROLS
                 PLAYER 1 (left)   PLAYER 2 (right)
    Move up      W                 UP arrow
    Move down    S                 DOWN arrow
    Move left    A                 LEFT arrow
    Move right   D                 RIGHT arrow

    Menus: UP / DOWN to choose, ENTER to select (mouse works on the home screen)
    Settings: LEFT / RIGHT to change a value
    ESC: go back / leave the match

RULES
    Hit the puck with your mallet into the other player's goal.
    Each player can only move in their own half of the table.
    A moving mallet hits the puck harder than a still one.
    After a goal, the player who was scored on gets the puck.
    First to 5 goals wins the match.

SCREENS
    Loading screen  -> small table with two mallets passing the puck + loading bar
    Home screen     -> New Game, How to Play, Settings, Exit
    How to Play     -> controls for both players and the rules
    Settings        -> song, volume, language (English, French, Spanish,
                       German), each player's mallet colour and look
                       (classic, ring, star, target)

FILES
    main.py                        window, OpenGL setup, main loop, switching screens
    GameComponents/Drawing.py      shapes, textures and text helpers (Labs 2, 7)
    GameComponents/Table.py        table size, goals, drawing the rink
    GameComponents/Mallet.py       a player's mallet: movement, own half, drawing
                                   with push/pop, translate, rotate (Lab 5)
    GameComponents/Puck.py         the puck: sliding, friction, wall bounce, goals
    GameComponents/Physics.py      mallet-puck collision (circle vs circle)
    GameComponents/Controls.py     keys for each player
    GameComponents/Appearance.py   mallet colours and styles
    GameComponents/GameSettings.py what the player chose in Settings
    GameComponents/Language.py     all the words in 4 languages
    GameComponents/Music.py        background songs and sound effects (pygame.mixer)
    Screens/LoadingScreen.py       loading screen
    Screens/MenuScreen.py          home screen
    Screens/HowToPlayScreen.py     how to play screen
    Screens/SettingsScreen.py      settings screen
    Screens/MatchScreen.py         the match: score, goals, winner
    images/table.png               table surface texture (with air holes)
    images/background.png          menu background texture
    music/song1-3.wav              the three songs
    sounds/hit.wav, goal.wav       puck hit and goal horn

WHO DID WHAT
    (name 1): ...
    (name 2): ...
    (name 3): ...
    (name 4): ...
