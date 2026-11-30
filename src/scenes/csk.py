"""Create Sound Bank menu"""
import pygame
from src.ui.button import Button
from src import settings
from src.assets import red_cross
import tkinter


class Csk:
    """The main app
    Arg: scm: current scene manager"""
    def __init__(self, scm):
        self.scm = scm
        self.clock = pygame.time.Clock()
        self.events = pygame.event.get()
        self.font =  pygame.font.SysFont("Times New Roman", 14)
        self.notes = ["C", "D", "E", "F", "G", "A", "B"]
        self.file_list = {"C", "D", "E", "F", "G", "A", "B"}
        self.buttons = [Button(200*settings.scalex, 100*n*settings.scaley, lambda: self.select_file(n), text=f"Select file for {self.notes(n)}") for n in range(len(self.notes)), 
            Button( settings.s_width - 50*settings.scalex, 0, lambda: self.leave(), image=red_cross, text=None)]

    def run(self):
        """Create sound bank menu loop"""
        while True:
            self.events = pygame.event.get()
            for event in self.events:
                if event.type == pygame.QUIT:
                    self.scm.current_scene = "quit"
                    
            if self.scm.current_scene != "csk":
                return self.app.current_scene
            
            settings.screen.fill(settings.grey)
            for btn in self.buttons:
                btn.update(self.events)

            pygame.display.flip()
            self.clock.tick(60)

    def leave(self):
        """Button leave interaction"""
        self.scm.current_scene = "main"

    def select_file(self, note):
        filename = filedialog.askopenfilename(title=f'Select a file for {note}')
        return filename