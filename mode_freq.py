from pathlib import Path
from grove.grove_ultrasonic_ranger import GroveUltrasonicRanger
import numpy as np
import sounddevice as sd
import RPi.GPIO as GPIO
import time
import pygame
import wave

### Constante/définition de variable
GPIO.setmode(GPIO.BCM)
ultrasonic_freq = GroveUltrasonicRanger(5)
ultrasonic_vol = GroveUltrasonicRanger(16)
distance_freq = 20 # init de la distance pr 1er itération
distance_vol = 20

freq_ech = 44100
WAVEFORM_PATH = Path(__file__).with_name("sine.wav")
stopped_last_time = True

with wave.open(str(WAVEFORM_PATH), "rb") as audio_file:
    #print(WAVEFORM_PATH.resolve(), audio_file.getcomptype(), audio_file.getcompname(), audio_file.getparams())
    if audio_file.getcomptype().lower() != "none":
        raise ValueError("le fichier audio doit être un wav PCM non compressé")
    if audio_file.getsampwidth() != 2:
        raise ValueError("le fichier audio doit être encodé en PCM 16 bits.")
    channels = audio_file.getnchannels()
    raw_audio = audio_file.readframes(audio_file.getnframes())
    
    

samples = np.frombuffer(raw_audio, dtype = "<i2").astype(np.float32) / 32768
if channels > 1:
    samples = samples.reshape(-1, channels).mean(axis=1)


periodic_samples = np.append(samples, samples[0])
current_frequency = 500
sample_position = [0.0]
playing = True
volume = 1.0

### fonction

def play_audio(outdata, frames, time, status):
    if not playing:
        outdata.fill(0)
        return
    
    step = current_frequency * len(samples) / freq_ech
    positions = (sample_position[0] + np.arange(frames) * step) % len(samples)
    outdata[:, 0] = volume * np.interp(positions, np.arange(len(periodic_samples)), periodic_samples,)
    sample_position[0]	 = (sample_position[0] + frames * step) % len(samples)
 
 
### Main program
 
with sd.OutputStream(samplerate=freq_ech, channels=1, device = 1, callback=play_audio,):
    while True:
        distance_brut_freq = ultrasonic_freq.get_distance()
        distance_freq = (0.8 * distance_freq + 0.2 * distance_brut_freq) #lissage de la distance
        
        distance_brut_vol = ultrasonic_vol.get_distance()
        distance_vol = min((0.8 * distance_vol + 0.2 * distance_brut_vol), 40)
        
        volume = distance_vol / 40
        
        ratio = (distance_freq/40)
        freq = ratio * 880 #la4 à 880hz au minimum
        
        if distance_freq > 40: #Arrêt de la note si dist > 40cm
            
            playing = False
            
        elif distance_freq <= 39: #Reprise de la note si dist <= 39 cm
            
            playing = True
        
        current_frequency = freq
        
        time.sleep(0.03)


GPIO.cleanup()



























        















































        



