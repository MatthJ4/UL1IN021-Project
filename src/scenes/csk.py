"""Create Sound Bank menu"""
import pygame
from src.ui.button import Button
from src import settings
from src.assets import red_cross
import tkinter
from tkinter import filedialog
import sqlite3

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
        self.buttons.append(Button(self.draw_window[0][0] + self.draw_window[1][0] - 50*settings.scalex, self.draw_window[0][1], lambda: self.leave(), image=red_cross))
        self.create_button = Button(self.draw_window[0][0] + self.draw_window[1][0] - 50*settings.scalex, self.draw_window[0][1] + self.draw_window[1][1], lambda: self.create_table(), text="Create sound table")
        self.namearea = tkinter.Entry(tkinter.Tk(), bg = "gray", width = 50, font = ("Arial", 14))

    def draw(self, events):
        """Draw sound bank creation popup"""   
        pygame.draw.rect(settings.screen, settings.dark_grey, self.draw_window) 
        self.namearea.pack()
        for btn in self.buttons:
            btn.update(events)
        if not None in self.file_dic.values() and self.namearea:
            self.create_button.update(events)

    def leave(self):
        """Popup remover button action"""
        self.app.ispopupcsk = False
        self.app.hasbeencreated = False
        print("works")

    def select_file(self, note):
        """If a file is selected adds it to the notes_dic"""
        root = tkinter.Tk()
        filename = filedialog.askopenfilename(title=f'Select a file for {note}', filetypes=[("Audio file", "*.wav")])
        root.destroy()
        if filename:
            self.file_dic[note] = filename

    def create_table(self, name):
        conn = sqlite3.connect("database/sb.db")
        cursor = conn.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS sounds(
        idsound INTEGER PRIMARY KEY AUTOINCREMENT,
        idbank INTEGER,
        soundaccess TEXT,
        FOREIGN KEY (idbank) REFERENCES soundbank(id))""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS soundbank(
        idbank INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL""")
        self.add_bank(name)
        for file in self.file_dic.values():
            self.add_sound(file)

    def add_sound(self, soundaccess):
        conn = sqlite3.connect("database/sb.db")
        cursor = conn.cursor()
        idbank = cursor.execute("SELECT MAX(id) FROM soundbank")
        cursor.execute("INSERT OR REPLACE INTO sounds (idbank, soundaccess) VALUES (?, ?)", (idbank, soundaccess))
        conn.commit()
        conn.close()

    def add_bank(self, name):
        conn = sqlite3.connect("database/sb.db")
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO soundbank name VALUES (?)", name)
        conn.commit()
        conn.close()
