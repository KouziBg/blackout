"""Tests du monstre : vision (can_see), patrouille, poursuite et changements d'état."""

import math
import random

import pytest

from blackout.ai.states import ChaseState, PatrolState
from blackout.entities import monster as monster_module
from blackout.entities.monster import Monster
from blackout.entities.player import Player
from blackout.world.maze import Maze
from blackout.world.rays import RayHit

# Couloir en L : on va de (1, 1) à (3, 1), puis on descend jusqu'à (3, 3).
L_CORRIDOR = Maze.from_text(
    """
    #####
    #...#
    ###.#
    ###.#
    #####
    """
)


def make_monster(x: float, y: float) -> Monster:
    return Monster(x, y, ChaseState())


# --- Faux rayon : on remplace cast_ray pour ne tester que notre code ---
# Le vrai cast_ray est écrit et testé par Chamss.
# Source : la fixture monkeypatch de pytest,
# https://docs.pytest.org/en/stable/how-to/monkeypatch.html


def fake_ray(wall_distance: float):
    """Crée un faux cast_ray qui touche toujours un mur à wall_distance, et note les angles reçus."""
    angles: list[float] = []

    def fake_cast_ray(maze, x, y, angle):
        angles.append(angle)
        return RayHit(distance=wall_distance, side=0, wall_x=0.0)

    return fake_cast_ray, angles


@pytest.fixture
def sees_player(monkeypatch) -> None:
    """Le mur est toujours très loin : le monstre voit le joueur (s'il est à moins de 8 cases)."""
    fake, _ = fake_ray(100.0)
    monkeypatch.setattr(monster_module, "cast_ray", fake)


@pytest.fixture
def blind(monkeypatch) -> None:
    """Le mur est toujours collé au monstre : il ne voit jamais le joueur."""
    fake, _ = fake_ray(0.0)
    monkeypatch.setattr(monster_module, "cast_ray", fake)


# --- Vision ---


def test_monster_sees_player_when_wall_is_behind(monkeypatch) -> None:
    fake, _ = fake_ray(5.0)
    monkeypatch.setattr(monster_module, "cast_ray", fake)
    # Joueur à 2 cases, mur à 5 : rien entre eux.
    assert make_monster(1.5, 1.5).can_see(Player(3.5, 1.5), L_CORRIDOR)


def test_monster_does_not_see_player_behind_a_wall(monkeypatch) -> None:
    fake, _ = fake_ray(1.0)
    monkeypatch.setattr(monster_module, "cast_ray", fake)
    # Joueur à 2 cases, mur à 1 : le mur les sépare.
    assert not make_monster(1.5, 1.5).can_see(Player(3.5, 1.5), L_CORRIDOR)


def test_monster_does_not_see_too_far(monkeypatch) -> None:
    fake, angles = fake_ray(100.0)
    monkeypatch.setattr(monster_module, "cast_ray", fake)
    # Joueur à 9 cases : trop loin, même sans mur, et aucun rayon n'est lancé.
    assert not make_monster(1.5, 1.5).can_see(Player(10.5, 1.5), L_CORRIDOR)
    assert angles == []


def test_ray_is_cast_towards_the_player(monkeypatch) -> None:
    fake, angles = fake_ray(100.0)
    monkeypatch.setattr(monster_module, "cast_ray", fake)
    # Joueur juste en dessous : y va vers le bas, donc l'angle vaut pi / 2.
    make_monster(1.5, 1.5).can_see(Player(1.5, 3.5), L_CORRIDOR)
    assert angles == [pytest.approx(math.pi / 2)]


# --- Poursuite (le monstre voit le joueur) ---


def test_monster_stays_in_chase(sees_player) -> None:
    monster = make_monster(1.5, 1.5)
    state = monster.state
    monster.update(Player(3.5, 3.5), L_CORRIDOR, 0.1)
    assert monster.state is state


def test_monster_moves_towards_next_cell(sees_player) -> None:
    monster = make_monster(1.5, 1.5)
    monster.update(Player(3.5, 3.5), L_CORRIDOR, 0.1)
    # Vitesse 1.5 pendant 0.1 s : 0.15 case vers la droite, sans bouger en y.
    assert abs(monster.x - 1.65) < 1e-9
    assert monster.y == 1.5


def test_monster_never_goes_through_walls(sees_player) -> None:
    monster = make_monster(1.5, 1.5)
    player = Player(3.5, 3.5)
    for _ in range(200):
        monster.update(player, L_CORRIDOR, 0.05)
        assert not L_CORRIDOR.is_wall(int(monster.x), int(monster.y))


def test_monster_reaches_the_player(sees_player) -> None:
    monster = make_monster(1.5, 1.5)
    player = Player(3.5, 3.5)
    for _ in range(200):
        monster.update(player, L_CORRIDOR, 0.05)
    assert (monster.x, monster.y) == (3.5, 3.5)


def test_path_recomputed_only_when_player_changes_cell(sees_player) -> None:
    monster = make_monster(1.5, 1.5)
    player = Player(3.5, 3.5)
    monster.update(player, L_CORRIDOR, 0.01)
    path = monster.path

    # Le joueur bouge mais reste dans la même case : même liste, pas de nouvel A*.
    player.x = 3.7
    monster.update(player, L_CORRIDOR, 0.01)
    assert monster.path is path

    # Le joueur change de case : un nouveau chemin est calculé.
    player.y = 2.5
    monster.update(player, L_CORRIDOR, 0.01)
    assert monster.path is not path
    assert monster.path[-1] == (3, 2)


# --- Perdre le joueur : 3 secondes sans le voir ---


def make_still_monster() -> Monster:
    """Monstre immobile : sinon il atteint le joueur, la distance vaut 0 et il le « voit »."""
    monster = make_monster(1.5, 1.5)
    monster.speed = 0.0
    return monster


def test_chase_continues_before_three_seconds(blind) -> None:
    monster = make_still_monster()
    player = Player(3.5, 3.5)
    # 29 images de 0.1 s : 2.9 s sans le voir, il poursuit encore.
    for _ in range(29):
        monster.update(player, L_CORRIDOR, 0.1)
    assert isinstance(monster.state, ChaseState)


def test_chase_gives_up_after_three_seconds(blind) -> None:
    monster = make_still_monster()
    player = Player(3.5, 3.5)
    # 31 images de 0.1 s : 3.1 s sans le voir, il repart en patrouille.
    for _ in range(31):
        monster.update(player, L_CORRIDOR, 0.1)
    assert isinstance(monster.state, PatrolState)


def test_seeing_the_player_resets_the_timer(monkeypatch) -> None:
    monster = make_still_monster()
    player = Player(3.5, 3.5)
    blind_ray, _ = fake_ray(0.0)
    seeing_ray, _ = fake_ray(100.0)

    # 2 s sans le voir, puis il le voit une fois, puis encore 2 s sans le voir.
    monkeypatch.setattr(monster_module, "cast_ray", blind_ray)
    for _ in range(20):
        monster.update(player, L_CORRIDOR, 0.1)
    monkeypatch.setattr(monster_module, "cast_ray", seeing_ray)
    monster.update(player, L_CORRIDOR, 0.1)
    monkeypatch.setattr(monster_module, "cast_ray", blind_ray)
    for _ in range(20):
        monster.update(player, L_CORRIDOR, 0.1)

    # 4 s au total sans le voir, mais jamais 3 s d'affilée : il poursuit toujours.
    assert isinstance(monster.state, ChaseState)


# --- Patrouille ---


def make_patrol_monster(seed: int) -> Monster:
    return Monster(1.5, 1.5, PatrolState(random.Random(seed)))


def test_patrol_switches_to_chase_when_player_seen(sees_player) -> None:
    monster = make_patrol_monster(0)
    monster.update(Player(3.5, 1.5), L_CORRIDOR, 0.1)
    assert isinstance(monster.state, ChaseState)


def test_patrol_moves_around_without_going_through_walls(blind) -> None:
    monster = make_patrol_monster(0)
    # Joueur dans le coin de mur (0, 0) : le monstre ne peut jamais l'atteindre.
    player = Player(0.5, 0.5)
    visited = set()
    for _ in range(300):
        monster.update(player, L_CORRIDOR, 0.05)
        cell = (int(monster.x), int(monster.y))
        assert not L_CORRIDOR.is_wall(*cell)
        visited.add(cell)
    # Il reste en patrouille et il a bougé : il est passé par plusieurs cases.
    assert isinstance(monster.state, PatrolState)
    assert len(visited) > 1


def test_patrol_is_reproducible_with_the_same_seed(blind) -> None:
    first = make_patrol_monster(42)
    second = make_patrol_monster(42)
    player = Player(3.5, 3.5)
    for _ in range(50):
        first.update(player, L_CORRIDOR, 0.05)
        second.update(player, L_CORRIDOR, 0.05)
    # Même graine : même « hasard », donc exactement le même trajet.
    assert (first.x, first.y) == (second.x, second.y)
