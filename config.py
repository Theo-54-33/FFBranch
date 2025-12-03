import os

WINDOW_WIDTH = 900
WINDOW_HEIGHT = 640
FPS = 30

PLAYER_BASE_HP = 120
PLAYER_BASE_MP = 60
PLAYER_BASE_ATK = 14
PLAYER_BASE_MGC = 16

# sauvegarde dans Documents pour éviter les problèmes de permissions
SAVE_FILE = os.path.join(os.path.expanduser("~"), "Documents", "FFBranch_savegame.json")
