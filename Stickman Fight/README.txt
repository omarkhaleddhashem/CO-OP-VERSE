==========================================
STICKMAN FIGHT
A 2-player stickman fighting game (Computer Graphics project)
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
                 PLAYER 1        PLAYER 2
    Move left    A               LEFT arrow
    Move right   D               RIGHT arrow
    Jump         W               UP arrow
    Block        S               DOWN arrow
    Punch        F               ENTER
    Kick         G               RIGHT SHIFT

    Menus: UP / DOWN to choose, ENTER to select (mouse works on the home screen)
    Settings: LEFT / RIGHT to change a value
    ESC: go back / leave the fight

RULES
    Punch = 8 damage, Kick = 12 damage, blocking takes only a quarter.
    A player with 0 health is K.O. First to win 2 rounds wins the match.

SCREENS
    Loading screen  -> two stickmen trading punches + loading bar
    Home screen     -> New Game, How to Play, Settings, Exit
    How to Play     -> controls for both players and the rules
    Settings        -> song, music volume, language (English, French,
                       Spanish, German), each player's colour and look
                       (nothing, headband, cap, crown)

FILES
    main.py                        window, OpenGL setup, main loop, switching screens
    GameComponents/Drawing.py      shapes, textures and text helpers (Labs 2, 7)
    GameComponents/Stickman.py     the fighter: movement, jumping, attacks, drawing
                                   with push/pop, translate, rotate, scale (Lab 5)
    GameComponents/Controls.py     keys for each player
    GameComponents/Appearance.py   colours and head accessories
    GameComponents/GameSettings.py what the player chose in Settings
    GameComponents/Language.py     all the words in 4 languages
    GameComponents/Music.py        background songs (pygame.mixer)
    Screens/LoadingScreen.py       loading screen
    Screens/MenuScreen.py          home screen
    Screens/HowToPlayScreen.py     how to play screen
    Screens/SettingsScreen.py      settings screen
    Screens/FightScreen.py         the fight: rounds, health bars, K.O., winner
    images/background.png          arena background texture
    music/song1-3.wav              the three songs

WHO DID WHAT
    (name 1): ...
    (name 2): ...
    (name 3): ...
    (name 4): ...
