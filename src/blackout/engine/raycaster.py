# Auteur : Chamss
"""Dessin des murs en fausse 3D."""

import math

import pygame

from blackout import config
from blackout.entities.player import Player
from blackout.world.maze import Maze
from blackout.world.rays import cast_ray

COULEUR_PLAFOND = (18, 18, 22)
COULEUR_SOL = (42, 40, 37)
COULEUR_MUR = (120, 150, 130)

# Plus on est loin, plus le mur est sombre. Au-delà de cette distance, il est presque noir.
DISTANCE_NOIRE = 8.0
# Assombrissement des faces horizontales (side = 1), pour bien voir les angles.
OMBRE_FACE = 0.7


def render_walls(surface: pygame.Surface, maze: Maze, player: Player) -> list[float]:
    """Dessine une colonne de mur par rayon.

    Renvoie la distance corrigée de l'effet fish-eye pour chaque colonne.
    Ce tableau sert ensuite à cacher les sprites derrière les murs.
    """
    largeur = surface.get_width()
    hauteur = surface.get_height()
    fov = config.FIELD_OF_VIEW

    # Plafond en haut, sol en bas.
    surface.fill(COULEUR_PLAFOND, (0, 0, largeur, hauteur // 2))
    surface.fill(COULEUR_SOL, (0, hauteur // 2, largeur, hauteur - hauteur // 2))

    profondeurs = []
    for colonne in range(largeur):
        # Angle du rayon : de -FOV/2 (bord gauche) à +FOV/2 (bord droit) autour du regard.
        angle_rayon = player.angle - fov / 2 + fov * colonne / (largeur - 1)
        hit = cast_ray(maze, player.x, player.y, angle_rayon)

        # Correction du fish-eye : distance perpendiculaire à l'écran.
        distance = hit.distance * math.cos(angle_rayon - player.angle)
        distance = max(distance, 0.0001)
        profondeurs.append(distance)

        # Plus le mur est proche, plus le trait est haut, sans dépasser l'image.
        hauteur_mur = min(hauteur, int(hauteur / distance))
        haut = (hauteur - hauteur_mur) // 2

        lumiere = max(0.08, 1 - distance / DISTANCE_NOIRE)
        if hit.side == 1:
            lumiere *= OMBRE_FACE
        couleur = tuple(int(composante * lumiere) for composante in COULEUR_MUR)

        pygame.draw.line(surface, couleur, (colonne, haut), (colonne, haut + hauteur_mur - 1))

    return profondeurs
