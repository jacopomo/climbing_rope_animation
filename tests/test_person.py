import numpy as np
import pytest

from rope_simul import config
from rope_simul.bolt import Bolt
from rope_simul.person import Person
from rope_simul.wall import Wall


def test_initialize_on_floor_moves_belayer_clear_of_wall():
    wall = Wall(inclination=0)
    bolt = Bolt(wall, -0.25 * wall.length)
    person = Person(rad=config.rad, bolt=bolt)

    person.initialize_on_floor()

    radius = person.rad / config.scale
    assert person.state[1] == radius
    assert np.isclose(wall.distance(person.state[:2]), radius)


def test_initialize_on_floor_keeps_clear_position():
    wall = Wall(inclination=15)
    bolt = Bolt(wall, -0.25 * wall.length)
    person = Person(rad=config.rad, bolt=bolt)

    person.initialize_on_floor()

    assert person.state[0] == bolt.pos()[0]
    assert person.state[1] == person.rad / config.scale
    assert wall.distance(person.state[:2]) > person.rad / config.scale


def test_initialize_on_floor_rejects_wall_with_no_safe_floor_position():
    wall = Wall(inclination=-90)
    bolt = Bolt(wall, -0.25 * wall.length)
    person = Person(rad=config.rad, bolt=bolt)

    with pytest.raises(ValueError, match='outside this wall'):
        person.initialize_on_floor()
