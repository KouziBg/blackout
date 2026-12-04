# Auteur : Noham
"""Monstre."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from blackout.world.rays import cast_ray

if TYPE_CHECKING:
    from blackout.ai.states import MonsterState
    from blackout.entities.player import Player
    from blackout.world.maze import Maze

VISION_MAX = 8.0


@dataclass
class Monster:
    """Position, vitesse, état courant et chemin à suivre."""

    x: float
    y: float
    state: MonsterState
    speed: float = 1.5
    path: list[tuple[int, int]] = field(default_factory=list)

    def update(self, player: Player, maze: Maze, dt: float) -> None:
        """Laisse l'état courant agir (déplacement compris), puis passe à l'état suivant."""
        self.state = self.state.update(self, player, maze, dt)

    def can_see(self, player: Player, maze: Maze) -> bool:
        """Indique si aucun mur ne sépare le monstre du joueur, avec cast_ray.

        On lance un rayon du monstre vers le joueur : si le premier mur touché
        est plus loin que le joueur, rien ne les sépare.

        Sources :
        - math.atan2 : https://docs.python.org/fr/3/library/math.html#math.atan2
          et https://fr.wikipedia.org/wiki/Atan2
        - Lancer de rayons sur une grille (DDA), même principe que cast_ray :
          https://lodev.org/cgtutor/raycasting.html
        - Ligne de vue sur une grille :
          https://www.redblobgames.com/grids/line-drawing/
        """
        dx = player.x - self.x
        dy = player.y - self.y
        distance = math.hypot(dx, dy)

        if distance > VISION_MAX:
            return False
        if distance == 0:
            return True

        angle = math.atan2(dy, dx)
        hit = cast_ray(maze, self.x, self.y, angle)

        return hit.distance > distance
