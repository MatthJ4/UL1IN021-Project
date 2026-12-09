"""Create Sound Bank menu"""
import pygame
from src.ui.button import Button
from src import settings
from src.assets import red_cross
from tkinter import filedialog

class Csk:
    """The main app
    Arg: scm: current scene manager"""
    def __init__(self, scm, app):
        self.scm = scm
        self.app = app
        self.font =  pygame.font.SysFont("Times New Roman", 14)
        self.note_list = ["C","D","E","F","G","A","B"]
        self.file_dic = {"C": None, "D": None, "E": None, "F": None, "G": None, "A": None, "B": None}
        self.buttons = [Button(settings.s_width // 2, (200 + n*100) *settings.scaley, lambda: self.select_file(self.note_list[n]), text=f"Select file for note {self.note_list[n]}" if self.file_dic[self.note_list[n]] is None else f"File : {self.files_dic[self.note_list[n]]}") for n in range(len(self.note_list))]
        self.draw_window = ((settings.s_width // 2 - 200*settings.scalex, self.buttons[0].y - 50*settings.scaley), (500, self.buttons[-1].y + 100*settings.scaley - self.buttons[0].y))
        print(self.draw_window)
        self.buttons.append(Button(self.draw_window[0][0] + self.draw_window[1][0] - 50*settings.scalex, self.draw_window[0][1], lambda: self.leave(), image=red_cross, text=None))

    def draw(self, events):
        """Draw sound bank creation popup"""   
        pygame.draw.rect(settings.screen, settings.dark_grey, self.draw_window)   
        for btn in self.buttons:
            btn.update(events)

    def leave(self):
        """Popup remover button action"""
        self.app.ispopupcsk = False
        self.app.hasbeencreated = False
        print("works")

    def select_file(self, note):
        filename = filedialog.askopenfilename(title=f'Select a file for {note}', filetypes=[("Audio file", "*.wav")])
        self.file_dic[n] == filename