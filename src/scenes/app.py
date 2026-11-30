import pygame
from src.ui.button import Button
from src import settings
from src.system.capteur import Instrument

class App:
    """The main app
    Arg: scm: current scene manager"""
    def __init__(self, scm):
        self.scm = scm
        self.instrument = Instrument()
        self.clock = pygame.time.Clock()
        self.events = pygame.event.get()
        self.font =  pygame.font.SysFont("Times New Roman", 14)
        self.buttons = [Button(200*settings.scalex, 100*settings.scaley, lambda: self.scm.change_mode(self.instrument), text="Change Gestophone mode"), 
            Button(200*settings.scalex, 100*settings.scaley, lambda: self.go_to_csk(), text="Sound bank selection")]

    def run(self):
        """ Main Menu run loop"""
        while True:
            self.events = pygame.event.get()
            for event in self.events:
                if event.type == pygame.QUIT:
                    self.scm.current_scene = "quit"
                    
            if self.scm.current_scene != "main":
                return self.app.current_scene
            
            settings.screen.fill(settings.grey)
            for btn in self.buttons:
                btn.update(self.events)
            self.instrument.update()

            pygame.display.flip()
            self.clock.tick(60)

    def go_to_csk(self):
        self.scm.current_scene = "csk"