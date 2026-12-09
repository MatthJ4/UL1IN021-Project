"""Create Sound Bank menu"""
import pygame
from src.ui.button import Button
from src import settings
from src.assets import red_cross
import tkinter

class Csk:
    """The main app
    Arg: scm: current scene manager"""
    def __init__(self, scm, app):
        self.scm = scm
        self.app = app
        self.font =  pygame.font.SysFont("Times New Roman", 14)
        self.file_dic = {"C": None, "D": None, "E": None, "F": None, "G": None, "A": None, "B": None}
        self.buttons = [Button(200*settings.scalex, 100*n*settings.scaley, lambda: self.select_file(n), text=f"Select file for note {n}" if self.file_dic[n] is None else f"File : {self.files_dic[n]}") for n in self.file_dic.keys()]
        self.draw_window = ((self.buttons[0].x - 50, self.buttons[0].y - 50), (self.buttons[-1].x + 50, self.buttons[-1].y + 50))
        self.buttons.append(Button(self.draw_window[1][0], self.draw_window[0][1], lambda: self.leave(), image=red_cross, text=None))

    def draw(self):
        """Draw sound bank creation popup"""   
        pygame.draw.rect(settings.screen, settings.dark_grey, self.draw_window)   
        for btn in self.buttons:
            btn.update(self.events)

    def leave(self):
        """Popup remover button action"""
        self.app.iscskpop = False

    def select_file(self, note):
        filename = filedialog.askopenfilename(title=f'Select a file for {note}', filetypes=[("Audio file","*.mp3", "*.wav", "*.pcm")])
        self.file_dic[n] == filename