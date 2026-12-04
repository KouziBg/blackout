# Auteur : Chamss
"""Calcul d'un rayon dans la grille, sans aucun affichage."""

import math
from dataclasses import dataclass

from blackout.world.maze import Maze

# Valeur utilisée à la place de 1 / 0 quand le rayon est parallèle à un axe.
INFINI = 1e30


@dataclass(frozen=True)
class RayHit:
    """Résultat d'un rayon.

    distance : distance brute entre l'origine et le mur touché.
    side : 0 si le rayon touche une face verticale, 1 pour une face horizontale.
    wall_x : position du point d'impact sur le mur, entre 0 et 1.
    """

    distance: float
    side: int
    wall_x: float


def cast_ray(maze: Maze, x: float, y: float, angle: float) -> RayHit:
    """Lance un rayon depuis (x, y) jusqu'au premier mur, avec l'algorithme DDA."""
    # Direction du rayon.
    dx = math.cos(angle)
    dy = math.sin(angle)

    # Case dans laquelle se trouve le rayon.
    map_x = int(x)
    map_y = int(y)

    # Distance parcourue par le rayon pour traverser une case entière en x, puis en y.
    delta_x = abs(1 / dx) if dx != 0 else INFINI
    delta_y = abs(1 / dy) if dy != 0 else INFINI

    # Sens du pas, et distance jusqu'à la première ligne verticale puis horizontale.
    if dx > 0:
        step_x = 1
        side_x = (map_x + 1 - x) * delta_x
    else:
        step_x = -1
        side_x = (x - map_x) * delta_x

    if dy > 0:
        step_y = 1
        side_y = (map_y + 1 - y) * delta_y
    else:
        step_y = -1
        side_y = (y - map_y) * delta_y

    # On saute de ligne en ligne jusqu'à entrer dans un mur.
    # La boucle s'arrête toujours : hors de la grille, is_wall renvoie True.
    while True:
        if side_x < side_y:
            # On franchit d'abord une ligne verticale : on change de colonne.
            distance = side_x
            side_x += delta_x
            map_x += step_x
            side = 0
        else:
            # On franchit d'abord une ligne horizontale : on change de ligne.
            distance = side_y
            side_y += delta_y
            map_y += step_y
            side = 1

        if maze.is_wall(map_x, map_y):
            break

    # Point d'impact sur le mur, puis sa position sur ce mur (entre 0 et 1).
    if side == 0:
        wall_x = y + distance * dy
    else:
        wall_x = x + distance * dx
    wall_x -= math.floor(wall_x)

    return RayHit(distance, side, wall_x)
