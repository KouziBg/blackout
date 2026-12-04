# Auteur : Maximilien
"""Contenu d'un étage."""

from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass, field

from blackout.world.items import Item, ItemKind
from blackout.world.maze import Maze

FUSES_PER_LEVEL = 3


def distances_from(maze: Maze, start: tuple[int, int]) -> dict[tuple[int, int], int]:
    """Distance en cases de chaque case de sol atteignable depuis start (BFS)."""
    distances = {start: 0}
    queue = deque([start])
    while queue:
        cell = queue.popleft()
        for neighbour in maze.neighbours(*cell):
            if neighbour not in distances:
                distances[neighbour] = distances[cell] + 1
                queue.append(neighbour)
    return distances


@dataclass
class Level:
    """Un étage : son labyrinthe, son départ, sa sortie, le monstre et les objets."""

    number: int
    maze: Maze
    start: tuple[int, int]
    exit: tuple[int, int]
    monster_start: tuple[int, int]
    items: dict[tuple[int, int], Item] = field(default_factory=dict)

    @classmethod
    def create(cls, number: int, seed: int | None = None) -> Level:
        """Génère un étage dont la taille grandit avec son numéro."""
        rng = random.Random(seed)
        size = 11 + 4 * (number - 1)
        maze = Maze.generate(size, size, seed)

        start = (1, 1)
        distances = distances_from(maze, start)
        exit_cell = max(distances, key=distances.get)
        farthest = distances[exit_cell]

        far_cells = [
            cell
            for cell, distance in distances.items()
            if 2 * distance >= farthest and cell not in (start, exit_cell)
        ]
        chosen = rng.sample(far_cells, FUSES_PER_LEVEL + 1)
        fuses, monster_start = chosen[:FUSES_PER_LEVEL], chosen[FUSES_PER_LEVEL]

        items = {cell: Item(ItemKind.FUSE) for cell in fuses}
        return cls(number, maze, start, exit_cell, monster_start, items)
