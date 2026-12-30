import pygame
import tkinter
from tkinter import filedialog

def choisir_wav(titre):
    """Ouvre la fenetre pour choisir un fichier .wav, renvoie son chemin (vide si on annule)"""
    root = tkinter.Tk()
    root.withdraw() # cache la mini fenetre vide que tkinter ouvre toujours
    chemin = filedialog.askopenfilename(parent=root, title=titre, filetypes=[("Audio file", "*.wav")])
    root.destroy()
    # on oublie les clics faits sur l'interface pendant que la fenetre etait ouverte
    pygame.event.clear(pygame.MOUSEBUTTONDOWN)
    return chemin
