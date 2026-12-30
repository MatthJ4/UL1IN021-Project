# Gestophone

Projet d'informatique réalisé à Sorbonne Université (UE UL1IN021, groupe MI-8B) par Jules, Jad, Aymeric et Mathieu.

Le Gestophone est un instrument de musique inspiré du thérémine : **on en joue sans le toucher**. Deux capteurs de distance mesurent la position des mains. Une main règle la hauteur de la note, l'autre règle le volume. Tout le reste (mode, sons, effets) se règle dans l'interface.

## Les deux modes

| Mode | Fonctionnement |
|---|---|
| **Fréquence** | La hauteur change en continu, comme sur un vrai thérémine. Plus la main est loin, plus le son est aigu (jusqu'à 880 Hz à 40 cm). |
| **Palier** | La hauteur change demi-ton par demi-ton : une note tous les 2 cm, jusqu'à 48 cm (de C4 à B5, soit 2 octaves). |

Dans les deux modes, il n'y a plus de son quand la main est trop loin.

## Matériel

- Raspberry Pi 4 avec un Grove Base Hat
- 2 capteurs de distance à ultrasons Grove
- 2 boutons Grove
- une enceinte ou un casque sur la prise jack
- un micro USB (seulement pour enregistrer un son)

### Branchements

| Port du Grove Base Hat | Composant | Rôle |
|---|---|---|
| D5 | Capteur à ultrasons | Hauteur de la note |
| D16 | Capteur à ultrasons | Volume (plus la main est loin, plus c'est fort) |
| D24 | Bouton | Descendre d'une octave |
| D26 | Bouton | Monter d'une octave |

## Installation

Sur le Raspberry Pi, dans un terminal :

```bash
# 1. Bibliothèques du système (son et fenêtre de choix de fichier)
sudo apt install libportaudio2 python3-tk

# 2. Récupérer le projet
git clone https://github.com/MatthJ4/UL1IN021-Project.git
cd UL1IN021-Project

# 3. Créer un environnement Python et installer les bibliothèques
python3 -m venv .venv
source .venv/bin/activate
pip install -r src/requirements.txt
pip install RPi.GPIO grove.py
```

## Lancer l'application

Brancher les capteurs, l'enceinte et le micro **avant** de lancer l'application, puis :

```bash
source .venv/bin/activate
python3 main.py
```

L'application fonctionne seulement sur le Raspberry Pi, car elle utilise les capteurs.

## Utilisation

- **Changer de mode** : bouton « Activer ce mode ». Le mode actif est entouré en vert.
- **Changer d'octave** : les deux boutons de l'instrument (2 octaves maximum vers le haut ou vers le bas).
- **Ajouter des effets** : curseurs « Reverb » et « Chorus », de 0 à 100 %.
- **Voir la note jouée** : elle est affichée au-dessus des curseurs.
- **Changer le son (mode fréquence)** : bouton « Choisir le son », avec un fichier `.wav` 16 bits.
- **Enregistrer un son (mode fréquence)** : bouton « Enregistrer un son ». Après 3 bips, le micro enregistre pendant 3 secondes. Le son est ensuite joué à sa vitesse normale quand la main est à 20 cm.
- **Créer une table de sons (mode palier)** : on choisit un fichier `.wav` pour chaque note.
- **Créer une banque de sons (mode palier)** : on choisit une table de sons pour chaque octave.

## Avancement

| N° | Fonctionnalité | État |
|---|---|---|
| F1 | Lecture des capteurs | Fait |
| F2 | Jouer le son | Fait |
| F3 | Changer le mode | Fait |
| F4 | Changer l'octave | Fait |
| F5 | Ajouter des effets | Fait |
| F6 | Lire des accompagnements musicaux | À faire |
| F7 | Enregistrer un son au micro | Fait |
| F8 | Modifier le son de l'instrument | En cours (fait en mode fréquence, les banques ne sont pas encore jouées en mode palier) |
| F9 | Créer une banque de sons | En cours (7 notes par table, il manque les dièses) |
| F10 | Créer une partition | À faire |
| F11 | Lire une partition | À faire |

Les effets devaient être réglés avec des potentiomètres. À cause d'un problème de lecture des entrées analogiques (I2C), nous les avons remplacés par des curseurs dans l'interface.

## Organisation du code

```
main.py                  fichier à lancer
database/sb.db           base de données (tables, banques et enregistrements)
enregistrements/         sons enregistrés au micro (créé au premier enregistrement)
src/
  scenemanager.py        ouvre et ferme l'application
  settings.py            taille de l'écran et couleurs
  assets.py              chargement des images
  scenes/
    app.py               écran principal
    cst.py               fenêtre pour créer une table de sons
    csb.py               fenêtre pour créer une banque de sons
    tables.py            liste des tables de sons
  system/
    capteur.py           lecture des capteurs et calcul du son
    effets.py            reverb et chorus
    micro.py             enregistrement au micro
  ui/
    button.py            boutons
    slider.py            curseurs
    fichier.py           fenêtre pour choisir un fichier .wav
```

## En cas de problème

| Problème | Solution |
|---|---|
| `No module named 'RPi'` | L'application est lancée sur un PC : il faut utiliser le Raspberry Pi. |
| L'application se fige | Vérifier que les deux capteurs sont bien branchés (D5 et D16). |
| Aucun son | Vérifier la sortie audio : lancer `python3 -m sounddevice` pour voir la liste, puis mettre le bon numéro dans `AUDIO_DEVICE` (fichier `src/system/capteur.py`). |
| « Aucun micro branché » | Brancher le micro USB, puis relancer l'application. |
