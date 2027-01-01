"""F7 : enregistrer un son avec le micro pour pouvoir le jouer en mode frequence"""
import os
import sqlite3
import time
import wave
import numpy as np
import sounddevice as sd

DOSSIER = "Son_mode_frequence" # les fichiers .wav sont ranges ici
DUREE = 3 # secondes d'enregistrement
SEUIL = 0.02 # en dessous, on considere que c'est du silence
TAILLE_MIN = 5000 # samples (environ 0.1 s), un son plus court ne donne rien de bien


def trouver_micro():
    """Renvoie le numero du premier appareil qui a une entree son, None s'il n'y en a pas"""
    appareils = sd.query_devices()
    for i in range(len(appareils)):
        if appareils[i]["max_input_channels"] > 0:
            return i
    return None


def bip(instrument):
    """Joue un petit bip avec l'instrument (pour le decompte)"""
    instrument.freq = 880
    instrument.volume = 0.5
    instrument.playing = True
    time.sleep(0.2)
    instrument.playing = False


def enregistrer():
    """Enregistre le micro, range le son dans un fichier et dans la base de donnees.
    Renvoie le chemin du fichier, ou None s'il n'y a pas de son utilisable"""
    micro = trouver_micro()
    freq_ech = int(sd.query_devices(micro)["default_samplerate"])
    son = sd.rec(DUREE * freq_ech, samplerate=freq_ech, channels=1, dtype="float32", device=micro)
    sd.wait() # on attend la fin de l'enregistrement
    son = nettoyer(son[:, 0])
    if son is None:
        return None

    # on cherche le premier numero libre : son_1.wav, son_2.wav, ...
    os.makedirs(DOSSIER, exist_ok=True)
    n = 1
    while os.path.exists(f"{DOSSIER}/son_{n}.wav"):
        n += 1
    chemin = f"{DOSSIER}/son_{n}.wav"

    with wave.open(chemin, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2) # 2 octets = 16 bits
        f.setframerate(freq_ech)
        f.writeframes((son * 32767).astype("<i2").tobytes())
    ajouter_dans_base(f"son_{n}", chemin)
    return chemin


def nettoyer(son):
    """Enleve le silence au debut et a la fin, et met le son au bon volume.
    Renvoie None s'il n'y a que du silence ou si le son est trop court"""
    maximum = np.max(np.abs(son))
    if maximum < SEUIL:
        return None
    son = son / maximum
    positions = np.where(np.abs(son) > 0.1)[0] # tous les endroits ou il y a du bruit
    son = son[positions[0]:positions[-1] + 1]
    if len(son) <= TAILLE_MIN:
        return None
    return son


def ajouter_dans_base(nom, chemin):
    """Ajoute le son enregistre dans la base de donnees"""
    os.makedirs("database", exist_ok=True)
    conn = sqlite3.connect("database/sb.db")
    conn.execute("""CREATE TABLE IF NOT EXISTS recordings(
    idrecord INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    soundaccess TEXT NOT NULL)""")
    conn.execute("INSERT INTO recordings (name, soundaccess) VALUES (?, ?)", (nom, chemin))
    conn.commit()
    conn.close()
