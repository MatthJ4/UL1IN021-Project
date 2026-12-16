import os
import pathlib
import pygame

python_folder = pathlib.Path(__file__)
folder = python_folder.parent.resolve()
assets_folder = os.path.join(folder, "assets")
red_cross = pygame.image.load(os.path.join(assets_folder, "redcross.png"))
red_cross = pygame.transform.scale(red_cross, (50,50))
red_cross = red_cross.convert_alpha()