"""Execute this python file to start the app"""

import os
from src.scenemanager import SceneManager

if __name__ == "__main__":
    # on se place dans le dossier du projet, sinon la base de donnees est creee ailleurs
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    SceneManager()
