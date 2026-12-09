import pygame
from src.ui.button import Button
from src import settings
from src.system.capteur import Instrument
from src.scenes.csk import Csk


class App:
    """The main app
    Arg: scm: current scene manager"""
    def __init__(self, scm):
        self.scm = scm
        self.instrument = Instrument()
        self.clock = pygame.time.Clock()
        self.events = pygame.event.get()
        self.font =  pygame.font.SysFont("Times New Roman", 14)
        self.buttons = [Button(200*settings.scalex, 100*settings.scaley, lambda: self.change_mode(), text="Change Gestophone mode"), 
        Button(500*settings.scalex, 100*settings.scaley, lambda: self.open_csk(), text="Sound bank selection")]
        self.ispopupcsk = False
        self.hasnotbeencreated = True

    def run(self):
        """ Main Menu run loop"""
        while True:
            self.events = pygame.event.get()
            for event in self.events:
                if event.type == pygame.QUIT:
                    self.scm.current_scene = "quit"
                    self.instrument.close()
                    
            if self.scm.current_scene != "main":
                return self.app.current_scene
            
            settings.screen.fill(settings.grey)
            if not self.ispopupcsk:
                self.hasnotbeencreated = True
                for btn in self.buttons:
                    btn.update(self.events)
            else:
                if self.hasnotbeencreated:
                    csk = Csk(self.scm, self)
                    self.hasnotbeencreated = False
                csk.draw(self.events)
            self.instrument.update()

            pygame.display.flip()
            self.clock.tick(240)

    def open_csk(self):
        print("fct open_csk called")
        self.ispopupcsk = True
        

    def change_mode(self):
        self.instrument.mode = not(self.instrument.mode)