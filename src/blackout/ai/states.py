# Auteur : Noham
"""Machine à états du monstre.

Chaque état est une classe avec une méthode update qui renvoie l'état suivant
(patron de conception « État »).

Source : https://refactoring.guru/fr/design-patterns/state
"""

from __future__ import annotations

import math
import random
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from blackout.ai.pathfinding import find_path

if TYPE_CHECKING:
    from blackout.entities.monster import Monster
    from blackout.entities.player import Player
    from blackout.world.maze import Maze

# Après 3 secondes sans voir le joueur, le monstre abandonne la poursuite.
LOSE_SIGHT_DELAY = 3.0


class MonsterState(ABC):
    """Un comportement du monstre."""

    @abstractmethod
    def update(
        self, monster: Monster, player: Player, maze: Maze, dt: float
    ) -> MonsterState:
        """Applique le comportement et renvoie l'état suivant."""


def move_along_path(monster: Monster, dt: float) -> None:
    """Avance vers le centre de la prochaine case du chemin, à la vitesse du monstre.

    Partagée par la patrouille et la poursuite : les deux suivent un chemin,
    seule la façon de le choisir change.

    Sources :
    - diviser (dx, dy) par la distance donne un vecteur unitaire (la direction seule),
      https://fr.wikipedia.org/wiki/Vecteur_unitaire
    - multiplier par dt pour avancer à la même vitesse quel que soit le nombre d'images par seconde,
      https://gameprogrammingpatterns.com/game-loop.html
    """
    # Pas de chemin : il reste sur place.
    if not monster.path:
        return

    cell_x, cell_y = monster.path[0]
    target_x = cell_x + 0.5
    target_y = cell_y + 0.5

    dx = target_x - monster.x
    dy = target_y - monster.y
    distance = math.hypot(dx, dy)
    step = monster.speed * dt

    if distance <= step:
        # Il arrive au centre de la case : on le pose dessus et on enlève la case du chemin.
        monster.x = target_x
        monster.y = target_y
        monster.path.pop(0)
    else:
        # Il avance d'un pas vers la case sans se téléporter.
        # Diviser par distance garde seulement la direction, step donne la longueur du pas.
        monster.x += dx / distance * step
        monster.y += dy / distance * step


def floor_cells(maze: Maze) -> list[tuple[int, int]]:
    """Renvoie toutes les cases de sol du labyrinthe, là où le monstre peut aller."""
    return [
        (x, y)
        for y in range(maze.height)
        for x in range(maze.width)
        if not maze.is_wall(x, y)
    ]


class PatrolState(MonsterState):
    """Le monstre se déplace entre des cases choisies au hasard.

    rng est le générateur de hasard : une graine fixe dans les tests pour avoir
    toujours le même résultat, un vrai hasard dans le jeu.
    Source : https://docs.python.org/fr/3/library/random.html#random.Random
    """

    def __init__(self, rng: random.Random | None = None) -> None:
        # Sans générateur donné, on en crée un nouveau (vrai hasard).
        self.rng = rng if rng is not None else random.Random()

    def update(
        self, monster: Monster, player: Player, maze: Maze, dt: float
    ) -> MonsterState:
        """Passe en poursuite s'il voit le joueur, sinon avance vers une case au hasard."""
        if monster.can_see(player, maze):
            return ChaseState(self.rng)

        # Arrivé au bout de son chemin : il choisit une nouvelle case et calcule le chemin avec A*.
        if not monster.path:
            monster_cell = (int(monster.x), int(monster.y))
            target = self.rng.choice(floor_cells(maze))
            monster.path = find_path(maze, monster_cell, target)
            # On retire la première case du chemin parce que le monstre est déjà dessus.
            if monster.path and monster.path[0] == monster_cell:
                monster.path.pop(0)

        move_along_path(monster, dt)
        return self


class ChaseState(MonsterState):
    """Le monstre poursuit le joueur en suivant le chemin donné par A*.

    Le chronomètre additionne dt (des secondes, pas des images), pour que 3 s
    durent 3 s quel que soit l'ordinateur.
    Sources : https://fr.wikipedia.org/wiki/Algorithme_A*
    et https://gameprogrammingpatterns.com/game-loop.html
    """

    def __init__(self, rng: random.Random | None = None) -> None:
        # Retient la case du joueur au dernier calcul, None au départ parce qu'on n'a encore jamais calculé de chemin.
        self.player_cell: tuple[int, int] | None = None
        # Chronomètre : temps passé sans voir le joueur, en secondes.
        self.time_unseen = 0.0
        # Gardé pour le redonner à la patrouille quand il abandonne.
        self.rng = rng

    def update(
        self, monster: Monster, player: Player, maze: Maze, dt: float
    ) -> MonsterState:
        """Recalcule le chemin si besoin et avance, ou repasse en patrouille après 3 s sans voir le joueur."""
        if monster.can_see(player, maze):
            # Il le voit : on remet le chronomètre à zéro.
            self.time_unseen = 0.0
        else:
            self.time_unseen += dt
            if self.time_unseen > LOSE_SIGHT_DELAY:
                # Il l'a perdu : il oublie le chemin vers le joueur et repart en patrouille.
                monster.path = []
                return PatrolState(self.rng)

        monster_cell = (int(monster.x), int(monster.y))
        player_cell = (int(player.x), int(player.y))

        # On relance A* seulement quand le joueur change de case ou que le chemin est vide.
        # Sinon on le calculerait 60 fois par seconde pour trouver le même chemin.
        if player_cell != self.player_cell or not monster.path:
            monster.path = find_path(maze, monster_cell, player_cell)
            self.player_cell = player_cell
            # On retire la première case du chemin parce que le monstre est déjà dessus.
            if monster.path and monster.path[0] == monster_cell:
                monster.path.pop(0)

        move_along_path(monster, dt)

        return self


class SearchState(MonsterState):
    """Le monstre fouille la dernière position connue du joueur."""

    def update(
        self, monster: Monster, player: Player, maze: Maze, dt: float
    ) -> MonsterState:
        raise NotImplementedError
