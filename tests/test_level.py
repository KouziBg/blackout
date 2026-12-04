# Auteur : Maximilien
"""Tests de Level.create."""

import pytest

from blackout.world.items import ItemKind
from blackout.world.level import Level, distances_from


@pytest.mark.parametrize("seed", range(20))
def test_exit_fuses_and_monster_are_on_floor(seed: int) -> None:
    level = Level.create(1, seed)
    cells = [level.start, level.exit, level.monster_start, *level.items]
    assert all(not level.maze.is_wall(x, y) for x, y in cells)


@pytest.mark.parametrize("number", [1, 2, 3, 5])
def test_there_are_exactly_three_fuses(number: int) -> None:
    level = Level.create(number, seed=number)
    assert len(level.items) == 3
    assert all(item.kind is ItemKind.FUSE for item in level.items.values())


@pytest.mark.parametrize("seed", range(20))
def test_special_cells_are_all_different(seed: int) -> None:
    level = Level.create(2, seed)
    cells = [level.start, level.exit, level.monster_start, *level.items]
    assert len(set(cells)) == len(cells)


def test_everything_is_reachable_from_start() -> None:
    level = Level.create(3, seed=7)
    reachable = distances_from(level.maze, level.start)
    assert level.exit in reachable
    assert level.monster_start in reachable
    assert all(cell in reachable for cell in level.items)


def test_exit_is_the_farthest_cell() -> None:
    level = Level.create(1, seed=4)
    distances = distances_from(level.maze, level.start)
    assert distances[level.exit] == max(distances.values())


def test_size_grows_with_the_floor_number() -> None:
    assert Level.create(1, seed=0).maze.width == 11
    assert Level.create(2, seed=0).maze.width == 15
    assert Level.create(3, seed=0).maze.height == 19


def test_same_seed_gives_same_level() -> None:
    first, second = Level.create(2, seed=42), Level.create(2, seed=42)
    assert first.maze.cells == second.maze.cells
    assert (first.exit, first.monster_start, first.items) == (
        second.exit,
        second.monster_start,
        second.items,
    )
