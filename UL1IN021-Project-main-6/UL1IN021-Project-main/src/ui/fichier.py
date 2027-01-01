import os
import time
import pygame
import tkinter
from tkinter import filedialog

#ancienne version (on peut pas clicker/selectionner des dossier
"""def choisir_wav(titre):
    #Ouvre la fenetre pour choisir un fichier .wav, renvoie son chemin (vide si on annule)
    root = tkinter.Tk()
    root.withdraw() # cache la mini fenetre vide que tkinter ouvre toujours
    chemin = filedialog.askopenfilename(parent=root, title=titre, filetypes=[("Audio file", "*.wav")])
    root.destroy()
    # on oublie les clics faits sur l'interface pendant que la fenetre etait ouverte
    pygame.event.clear(pygame.MOUSEBUTTONDOWN)
    return chemin"""

DOSSIER_SONS = "Son_mode_frequence"

def choisir_wav(titre):
    """Ouvre une fenêtre pour choisir un fichier .wav et renvoit son chemin"""
    while pygame.mouse.get_pressed()[0]:
        pygame.event.pump()
        time.sleep(0.01)
    pygame.event.pump()
    
    os.makedirs(DOSSIER_SONS, exist_ok=True)
    root = tkinter.Tk()
    root.withdraw() #cache la mini fenêtre vide de tkinter
    chemin = filedialog.askopenfilename(parent=root, title=titre, initialdir=os.path.abspath(DOSSIER_SONS), filetypes=[("Audio file", "*.wav")])
    root.destroy()
    
    pygame.event.clear(pygame.MOUSEBUTTONDOWN)
    return chemin