                 BATTLE GROUND
     2-Player Tank Battle  -  Computer Graphics Project


Two tanks fight in a 3D arena on the same keyboard.
Each hit takes one bar (20 health) off the enemy. The first tank to
destroy the other wins the round, and the score keeps counting until
you go back to the menu.


TEAM MEMBERS
------------
  1. Abdelwahab Ashraf
  2. Lojin Mohamed
  3. Mohanad Emad
  4. Abdelrahman Mostafa


HOW TO RUN
----------
  Needs Python 3.10 and these libraries:
      pip install pygame PyOpenGL Pillow

  Then, inside the game folder:
      python main.py



CONTROLS
--------
  Menus .............. mouse (click the buttons)

  PLAYER 1 (blue)
    W / S ............ move forward / backward
    A / D ............ turn left / right
    SPACE ............ fire

  PLAYER 2 (red)
    UP / DOWN ........ move forward / backward
    LEFT / RIGHT ..... turn left / right
    ENTER ............ fire

  Skin picker ........ Player 1: A / D    Player 2: LEFT / RIGHT
                       (or click the < > arrows)

  R .................. play the next round (after a tank is destroyed)
  ESC ................ back to the main menu


GAME FLOW
----------
  Main menu -> START -> choose a map (3 maps) -> choose tank skins
  -> START BATTLE -> fight!

  Power-up tokens appear in the arena every few seconds.
  Drive over one to collect it:
    GREEN  (health) ... health back to full
    YELLOW (rapid) .... shoot twice as fast for 5 seconds
    BLUE   (shield) ... bubble that blocks all damage for 10 seconds
    RED    (rocket) ... 4 rockets fall on the enemy tank (20 damage each)


WHO DID WHAT
--------------------------------------------------
  ABDELWAHAB ASHRAF  -  Main game & HUD
    main.py
        window and OpenGL setup, 2D menu projection and 3D camera,
        the screen system (menu, settings, how to play, map select,
        skin select, game), the main game loop, rounds and score
    GameComponents/HUD.py         health bars, score, power-up timers,
                                  game-over panel
    GameComponents/Audio.py       shot, hit and game-over sounds
    GameComponents/background.py  menu background image

  LOJIN MOHAMED  -  Arena, maps & collisions
    GameComponents/Arena.py           3D arena: floor, markings, brick walls
    GameComponents/Maps.py            the 3 maps (Concrete Yard,
                                      Desert Outpost, Frozen Base)
    GameComponents/Obstacles.py       metal crates and concrete barriers
    GameComponents/Shapes.py          shaded boxes and low-poly balls
                                      (fake lighting)
    GameComponents/Collision.py       circle and rotated-rectangle tests
    GameComponents/MapSelectPanel.py  map selection screen with previews

  MOHANAD EMAD  -  Tanks & combat
    GameComponents/Tank.py      3D tank model, movement, shooting,
                                health, skins on the tank
    GameComponents/Bullet.py    shells and what they hit
    GameComponents/Effects.py   explosions and the shield bubble
    GameComponents/PowerUps.py  power-up tokens and falling rockets

  ABDELRAHMAN MOSTAFA  -  Menus & interface
    GameComponents/UI.py               shared menu style (panels,
                                       buttons, text as textures)
    GameComponents/Buttons.py          main menu buttons
    GameComponents/Title.py            "BATTLE GROUND" title
    GameComponents/SettingsPanel.py    music choice and volume
    GameComponents/HowToPlayPanel.py   controls screen
    GameComponents/SkinSelectPanel.py  skin picker with rotating 3D tanks
    GameComponents/Skins.py            loading the skin textures


--------------------------------------------------
FOLDERS
--------------------------------------------------
  main.py           start the game from here
  GameComponents/   all the game classes (one topic per file)
  Assets/           images and textures (background, title, skins),
                    font, music and sound effects

  Font: Black Ops One (SIL Open Font License, see Assets/fonts).
