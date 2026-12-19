"""Effets audio (reverb et chorus) faits avec numpy.
Chaque effet traite un bloc de samples (tableau numpy) et garde en memoire
la fin du bloc precedent pour que le son soit continu d'un bloc a l'autre.
Le reglage pot va de 0 (pas d'effet) a 1 (effet a fond)."""
import numpy as np

FREQ_ECH = 44100
TAILLE_BLOC = 256  # nb de samples par bloc, doit etre plus petit que tous les delais de la reverb
SEUIL_POT = 0.03   # en dessous, on considere que le potentiometre est a 0

# Delais de la reverb en samples (valeurs de la reverb "Freeverb")
DELAIS_COMB = [1116, 1188, 1277, 1356]
DELAIS_ALLPASS = [556, 441]


class Reverb:
    """Reverb de Schroeder : 4 filtres en peigne en parallele puis 2 filtres passe-tout"""

    def __init__(self):
        # un buffer par filtre, qui contient les derniers samples (le plus ancien en premier)
        self.buffers_comb = [np.zeros(d, dtype=np.float32) for d in DELAIS_COMB]
        self.buffers_allpass = [np.zeros(d, dtype=np.float32) for d in DELAIS_ALLPASS]

    def comb(self, x, i, retour):
        # y[n] = x[n] + retour * y[n - delai]
        buf = self.buffers_comb[i]
        n = len(x)
        y = x + retour * buf[:n]
        self.buffers_comb[i] = np.concatenate((buf[n:], y))
        return y

    def allpass(self, x, i):
        # v[n] = x[n] + g * v[n - delai] ; y[n] = -g * v[n] + v[n - delai]
        g = 0.5
        buf = self.buffers_allpass[i]
        n = len(x)
        v = x + g * buf[:n]
        y = -g * v + buf[:n]
        self.buffers_allpass[i] = np.concatenate((buf[n:], v))
        return y

    def process(self, x, pot):
        if pot < SEUIL_POT:
            # on fait quand meme tourner la reverb avec du silence pour vider les buffers
            pot = 0.0
        retour = 0.70 + 0.27 * pot  # plus le pot est haut, plus la reverb est longue
        wet = 0.6 * pot             # proportion de son avec effet

        somme = np.zeros(len(x), dtype=np.float32)
        for i in range(len(DELAIS_COMB)):
            somme += self.comb(x * 0.25, i, retour)
        for i in range(len(DELAIS_ALLPASS)):
            somme = self.allpass(somme, i)

        return (1 - wet) * x + wet * somme


class Chorus:
    """Chorus : on melange le son avec une copie retardee dont le retard bouge lentement"""

    def __init__(self):
        self.retard_base = 0.020 * FREQ_ECH   # 20 ms
        self.profondeur_max = 0.006 * FREQ_ECH  # +/- 6 ms max
        self.vitesse = 0.8  # Hz, vitesse de l'oscillation du retard
        self.phase = 0.0
        taille = int(self.retard_base + self.profondeur_max) + 2
        self.historique = np.zeros(taille, dtype=np.float32)

    def process(self, x, pot):
        n = len(x)
        # on colle l'historique avant le bloc pour pouvoir lire dans le passe
        tout = np.concatenate((self.historique, x))
        h = len(self.historique)
        self.historique = tout[-h:]

        # on fait avancer la phase meme si l'effet est coupe
        t = self.phase + 2 * np.pi * self.vitesse * np.arange(n) / FREQ_ECH
        self.phase = (self.phase + 2 * np.pi * self.vitesse * n / FREQ_ECH) % (2 * np.pi)

        if pot < SEUIL_POT:
            return x

        profondeur = pot * self.profondeur_max  # plus le pot est haut, plus ca ondule
        wet = 0.5 * pot                         # a 0.5 on a autant de son direct que de copie
        retard = self.retard_base + profondeur * np.sin(t)
        positions = h + np.arange(n) - retard
        copie = np.interp(positions, np.arange(len(tout)), tout)
        return (1 - wet) * x + wet * copie
