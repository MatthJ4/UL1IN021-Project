import pygame
from src import settings
from src.scenes.app import App
from src.system.capteur import Instrument
                
class SceneManager:
    """Scene manager, help change the scene to another scene"""
    # On init pas pygame ici pour pb avec sounddevice
    #pygame.init()
    #pygame.mixer.init()
    def __init__(self):
        pygame.display.set_caption("Gestophone.exe")
        self.current_scene = "main"
        self.scenes = {"main": App(self)}
        self.run()
        
    def run(self):
        """Scene manager run loop"""
        while True:
            scene = self.scenes[self.current_scene]
            scene.run()
            if self.current_scene == "quit":
                pygame.quit()
                break

    def change_scene(self, scene: str):
        """Change the current scene to scene"""
        self.current_scene = scene
        