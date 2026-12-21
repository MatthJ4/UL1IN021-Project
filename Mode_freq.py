from pathlib import Path
from grove.grove_ultrasonic_ranger import GroveUltrasonicRanger
import numpy as np
import sounddevice as sd
import RPi.GPIO as GPIO
import time
import pygame
import wave
from grove.adc import ADC
from src.system.effets import Reverb, Chorus, TAILLE_BLOC




def trouver_adc():
    """Cherche l'ADC du Grove Base Hat (adresse 0x04 ou 0x08 selon la version du hat).
    Renvoie None si on le trouve pas : dans ce cas on joue sans effets au lieu de planter."""
    for adresse in [0x04, 0x08]:
        adc = ADC(adresse)
        try:
            adc.read(0)
            print("ADC trouve a l'adresse", hex(adresse))
            return adc
        except SystemExit: # grove fait sys.exit(2) quand le hat repond pas en I2C
            pass
    print("ADC pas trouve -> potentiometres ignores, pas d'effets (verifier que l'I2C est active)")
    return None

### Constante/définition de variable
GPIO.setmode(GPIO.BCM)

# PORT 24 button octave down PORT 26 button octave up
bouton_1 = 24
bouton_2 = 26

# Configuration des bouttons
GPIO.setup(bouton_1, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(bouton_2, GPIO.IN, pull_up_down=GPIO.PUD_UP)

etat_precedent_1 = GPIO.HIGH
etat_precedent_2 = GPIO.HIGH

ultrasonic_freq = GroveUltrasonicRanger(5) #capteur pr freq
ultrasonic_vol = GroveUltrasonicRanger(16) #capteur pr volume
distance_freq = 20 # init de la distance pr 1er itération
distance_vol = 20
octave = 0
dic_octave = {
    -2: 1/4,
    -1: 1/2,
     0: 1,
     1: 2,
     2: 4
}


freq_ech = 44100 #on définis la freq d'échantillonage au standard 44100 hz
WAVEFORM_PATH = Path(__file__).with_name("sine.wav") #on utilise sine.wav ici, à terme menu déroulant avec plusieurs choix


with wave.open(str(WAVEFORM_PATH), "rb") as audio_file: #on ouvre le fichier audio et on check le format
    # ouvre le fichier wav et le lis en binaire
    if audio_file.getcomptype().lower() != "none":
        raise ValueError("le fichier audio doit être un wav PCM non compressé")
    if audio_file.getsampwidth() != 2:
        raise ValueError("le fichier audio doit être encodé en PCM 16 bits.")
    
    #on récupére le nb de canaux et les données brut
    channels = audio_file.getnchannels() 
    raw_audio = audio_file.readframes(audio_file.getnframes())
    
    
# On convertit les octet PCM 16 bit en float32
samples = np.frombuffer(raw_audio, dtype = "<i2").astype(np.float32) / 32768
if channels > 1:
    # si le wav est stereo ou plus, on le met en mono
    samples = samples.reshape(-1, channels).mean(axis=1)

# on ajoute la fin du sample au début pour que la loop soit fluide
periodic_samples = np.append(samples, samples[0])
current_frequency = 500
sample_position = [0.0] #définition sous forme de liste pour changer la variable dans le while facilement
playing = True
volume = 1.0

# effets : potentiometre reverb sur A4, potentiometre chorus sur A6
adc = trouver_adc()
pot_reverb = 0.0 # entre 0 et 1
pot_chorus = 0.0
reverb = Reverb()
chorus = Chorus()

### fonction

def play_audio(outdata, frames, time, status): # la fonction qui joue le son
    if not playing: # Si on joue pas, on envoie du silence dans les effets (pour garder la fin de la reverb)
        son = np.zeros(frames, dtype=np.float32)
    else:
        # on convertit la freq demandé en vitesse de lecture du sample
        step = current_frequency * len(samples) / freq_ech
        #calcule les position de lecture du sample
        positions = (sample_position[0] + np.arange(frames) * step) % len(samples)
        # lit la forme de l'onde à la position et met le son au bon volume calculer dans la boucle while
        son = volume * np.interp(positions, np.arange(len(periodic_samples)), periodic_samples,)
        # on stock la position pour reprendre au bon endroit plus tard
        sample_position[0]	 = (sample_position[0] + frames * step) % len(samples)

    # on ajoute les effets avant de sortir le son
    son = chorus.process(son, pot_chorus)
    son = reverb.process(son, pot_reverb)
    outdata[:, 0] = np.clip(son, -1, 1) # on evite que ca sature
 
 
### Main program
 
with sd.OutputStream(samplerate=freq_ech, channels=1, device = 1, blocksize=TAILLE_BLOC, callback=play_audio,):
    while True:
        #On gère les états des boutons
        etat_actuel_1 = GPIO.input(bouton_1)
        etat_actuel_2 = GPIO.input(bouton_2)

        # Détection des boutons
        if etat_precedent_1 == GPIO.HIGH and etat_actuel_1 == GPIO.LOW:
            if octave > -2:
                octave -= 1
            

        if etat_precedent_2 == GPIO.HIGH and etat_actuel_2 == GPIO.LOW:
            if octave < 2:
                octave += 1

        # Mémorisation des états
        etat_precedent_1 = etat_actuel_1
        etat_precedent_2 = etat_actuel_2





        # on gère la distance du capteur de frequence et du capteur de volume
        distance_brut_freq = ultrasonic_freq.get_distance()
        distance_freq = (0.8 * distance_freq + 0.2 * distance_brut_freq) #lissage de la distance
        
        distance_brut_vol = ultrasonic_vol.get_distance()
        distance_vol = min((0.8 * distance_vol + 0.2 * distance_brut_vol), 40)
        
        volume = distance_vol / 40 #on normalise le volume en fct de la distance entre 0 et 1
        
        ratio = (distance_freq/40) #ratio fct de la distance
        freq = (ratio * 880) * dic_octave[octave]
         #la4 à 880hz au minimum. On multiplie par la valeur renvoyé par le dictionnaire pour modifié l'octave.
        
        if distance_freq > 40: #Arrêt de la note si dist > 40cm
            
            playing = False
            
        elif distance_freq <= 39: #Reprise de la note si dist <= 39 cm
            
            playing = True
        
        current_frequency = freq #on actualise la freq qui sera lu dans play_audio

        # lecture des potentiometres (adc.read donne une valeur entre 0 et 1000)
        if adc is not None:
            pot_reverb = adc.read(4) / 1000
            pot_chorus = adc.read(6) / 1000
        
        time.sleep(0.03)


GPIO.cleanup()

















        















































        