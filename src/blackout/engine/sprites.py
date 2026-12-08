# Auteur : Hamza
"""Dessin du monstre et des objets dans la vue 3D."""

import math
from dataclasses import dataclass

import pygame

from blackout import config
from blackout.entities.player import Player

# Même assombrissement que les murs : au-delà de cette distance, presque noir.
DISTANCE_NOIRE = 8.0
# En dessous de cette distance, le sprite est collé à la caméra : on ne le dessine pas.
DISTANCE_MIN = 0.2


@dataclass
class Sprite:
    """Image placée dans le monde, en unités de grille."""

    x: float
    y: float
    image: pygame.Surface
    height: float = 1.0


def image_monstre() -> pygame.Surface:
    """Silhouette rouge sombre avec deux yeux qui brillent."""
    image = pygame.Surface((32, 48), pygame.SRCALPHA)
    pygame.draw.ellipse(image, (110, 10, 10), (4, 14, 24, 34))
    pygame.draw.circle(image, (130, 15, 15), (16, 11), 9)
    pygame.draw.circle(image, (255, 230, 120), (12, 10), 2)
    pygame.draw.circle(image, (255, 230, 120), (20, 10), 2)
    return image


def image_fusible() -> pygame.Surface:
    """Petit fusible jaune avec deux embouts gris."""
    image = pygame.Surface((8, 12), pygame.SRCALPHA)
    pygame.draw.rect(image, (240, 200, 40), (1, 2, 6, 8))
    pygame.draw.rect(image, (160, 160, 160), (2, 0, 4, 2))
    pygame.draw.rect(image, (160, 160, 160), (2, 10, 4, 2))
    return image


def render_sprites(
    surface: pygame.Surface,
    sprites: list[Sprite],
    player: Player,
    depth: list[float],
) -> None:
    """Dessine les sprites du plus loin au plus proche, cachés par les murs."""
    largeur = surface.get_width()
    hauteur = surface.get_height()
    fov = config.FIELD_OF_VIEW

    # Le plus loin d'abord, pour que les sprites proches passent devant.
    tries = sorted(sprites, key=lambda s: (s.x - player.x) ** 2 + (s.y - player.y) ** 2, reverse=True)

    for sprite in tries:
        dx = sprite.x - player.x
        dy = sprite.y - player.y

        # Angle du sprite par rapport au regard, ramené entre -pi et pi.
        angle = math.atan2(dy, dx) - player.angle
        angle = (angle + math.pi) % (2 * math.pi) - math.pi

        # Même correction du fish-eye que pour les murs.
        distance = math.hypot(dx, dy) * math.cos(angle)
        if distance < DISTANCE_MIN:
            continue

        # Colonne du centre du sprite : même formule que les rayons, à l'envers.
        centre_x = (angle + fov / 2) / fov * (largeur - 1)

        # Un mur à cette distance mesure hauteur / distance : le sprite en est une fraction.
        hauteur_mur = hauteur / distance
        taille = int(hauteur_mur * sprite.height)
        if taille <= 0:
            continue
        largeur_sprite = int(taille * sprite.image.get_width() / sprite.image.get_height())
        if largeur_sprite <= 0:
            continue

        gauche = int(centre_x - largeur_sprite / 2)
        if gauche + largeur_sprite < 0 or gauche >= largeur:
            continue

        # Le sprite est posé sur le sol, comme le bas des murs.
        bas = hauteur / 2 + hauteur_mur / 2
        haut = int(bas - taille)

        image = pygame.transform.scale(sprite.image, (largeur_sprite, taille))
        lumiere = max(0.08, 1 - distance / DISTANCE_NOIRE)
        gris = int(255 * lumiere)
        image.fill((gris, gris, gris), special_flags=pygame.BLEND_RGB_MULT)

        # Colonne par colonne : on ne dessine que si le sprite est devant le mur.
        for i in range(largeur_sprite):
            colonne = gauche + i
            if 0 <= colonne < largeur and distance < depth[colonne]:
                surface.blit(image, (colonne, haut), (i, 0, 1, taille))
