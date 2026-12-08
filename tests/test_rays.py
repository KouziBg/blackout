# Auteur : Chamss
import math

import pytest

from blackout.world.maze import Maze
from blackout.world.rays import cast_ray

COULOIR = Maze.from_text(
    """
    ######
    #....#
    ######
    """
)

SALLE = Maze.from_text(
    """
    ######
    #....#
    #....#
    #....#
    ######
    """
)

GRANDE_SALLE = Maze.from_text(
    """
    #######
    #.....#
    #.....#
    #.....#
    #######
    """
)


def test_rayon_vers_la_droite() -> None:
    hit = cast_ray(COULOIR, 1.5, 1.5, 0)
    assert hit.distance == pytest.approx(3.5)
    assert hit.side == 0


def test_rayon_vers_la_gauche() -> None:
    hit = cast_ray(SALLE, 3.5, 2.5, math.pi)
    assert hit.distance == pytest.approx(2.5)
    assert hit.side == 0
    assert hit.wall_x == pytest.approx(0.5)


def test_rayon_vers_le_bas() -> None:
    hit = cast_ray(SALLE, 2.5, 1.5, math.pi / 2)
    assert hit.distance == pytest.approx(2.5)
    assert hit.side == 1


def test_rayon_en_diagonale() -> None:
    hit = cast_ray(SALLE, 1.2, 3.5, -math.pi / 4)
    assert hit.distance == pytest.approx(5 / math.sqrt(2))
    assert hit.side == 1
    assert hit.wall_x == pytest.approx(0.7)


def test_exemple_a_30_degres() -> None:
    hit = cast_ray(GRANDE_SALLE, 1.5, 3.5, -math.pi / 6)
    assert hit.distance == pytest.approx(5.0)
    assert hit.side == 1
    assert hit.wall_x == pytest.approx(1.5 + 5 * math.cos(math.pi / 6) - 5)


@pytest.mark.parametrize("angle", [0, math.pi / 2, math.pi, -math.pi / 2])
def test_axes_sans_division_par_zero(angle: float) -> None:
    hit = cast_ray(SALLE, 2.5, 2.5, angle)
    assert hit.distance > 0


def test_le_point_d_impact_est_dans_un_mur() -> None:
    for i in range(36):
        angle = i * math.pi / 18
        hit = cast_ray(SALLE, 2.3, 2.6, angle)
        x = 2.3 + (hit.distance + 0.001) * math.cos(angle)
        y = 2.6 + (hit.distance + 0.001) * math.sin(angle)
        assert SALLE.is_wall(int(x), int(y))
        assert 0 <= hit.wall_x < 1
