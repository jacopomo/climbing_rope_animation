import numpy as np
from unittest.mock import Mock
from rope_simul.rope import Rope


def helper_create_mock_entities(
    belayer_pos=(0.0, 0.0),
    bottom_bolt_pos=(0.0, 2.0),
    top_bolt_pos=(0.0, 10.0),
    climber_pos=(0.0, 12.0)
):
    """
    Helper to set up mock belayer, climber, and bolts with controllable positions.
    By default:
      - belayer -> bottom_bolt distance = 2.0m
      - bottom_bolt -> top_bolt distance = 8.0m
      - top_bolt -> climber distance    = 2.0m
      - Total geometric distance        = 12.0m
    """
    belayer = Mock()
    belayer.state = list(belayer_pos) + [0.0, 0.0]  # x, y, vx, vy

    climber = Mock()
    climber.state = list(climber_pos) + [0.0, 0.0]

    bolt_bottom = Mock()
    bolt_bottom.pos.return_value = np.array(bottom_bolt_pos)

    bolt_top = Mock()
    bolt_top.pos.return_value = np.array(top_bolt_pos)

    bolts = [bolt_bottom, bolt_top]
    
    return belayer, climber, bolts


def test_calculate_distance():
    # Test path segment sum: belayer->bottom_bolt + bottom_bolt->top_bolt + top_bolt->climber
    # Distance = 2.0 + 8.0 + 2.0 = 12.0 meters
    belayer, climber, bolts = helper_create_mock_entities()
    rope = Rope(specifics=(100.0, 10.0), belayer=belayer, climber=climber, bolts=bolts, slack=0.0)

    dist = rope.calculate_distance()
    expected = 12.0

    assert np.all(np.isclose(dist, expected, atol=1e-7)), (
        f"Rope calculate_distance failed! Got {dist}, expected {expected}"
    )


def test_stretch():
    # Initial distance is 12.0m, slack is 1.0m, so rest length l0 = 13.0m
    belayer, climber, bolts = helper_create_mock_entities()
    rope = Rope(specifics=(100.0, 10.0), belayer=belayer, climber=climber, bolts=bolts, slack=1.0)

    # 1. No stretch scenario (current distance 12.0m <= rest length 13.0m)
    stretch_no_fall = rope.stretch()
    expected_no_fall = 0.0
    assert np.all(np.isclose(stretch_no_fall, expected_no_fall, atol=1e-7)), (
        f"Stretch when slack exists failed! Got {stretch_no_fall}, expected {expected_no_fall}"
    )

    # 2. Climber falls: move climber down to (0.0, 6.0), increasing geometric distance to 14.0m
    climber.state = [0.0, 6.0, 0.0, 0.0]
    stretch_fall = rope.stretch()
    expected_fall = 1.0  # 14.0m current - 13.0m rest length

    assert np.all(np.isclose(stretch_fall, expected_fall, atol=1e-7)), (
        f"Stretch during fall failed! Got {stretch_fall}, expected {expected_fall}"
    )


def test_elastic_force():
    # Force formula: F = -k1*s - k3*s^3
    # k1 = 100.0, k3 = 50.0
    # Rest length l0 = 12.0m (slack = 0.0)
    belayer, climber, bolts = helper_create_mock_entities()
    rope = Rope(specifics=(100.0, 50.0), belayer=belayer, climber=climber, bolts=bolts, slack=0.0)

    # Move climber to create stretch s = 2.0m
    climber.state = [0.0, 6.0, 0.0, 0.0]
    
    force = rope.elastic_force()
    # Expected: -100.0*(2.0) - 50.0*(2.0^3) = -200.0 - 400.0 = -600.0 N
    expected = -600.0

    assert np.all(np.isclose(force, expected, atol=1e-7)), (
        f"Elastic force calculation failed! Got {force}, expected {expected}"
    )


def test_elastic_energy():
    # Energy formula: U = 0.5*k1*s^2 + 0.25*k3*s^4
    # k1 = 100.0, k3 = 50.0
    # Rest length l0 = 12.0m (slack = 0.0)
    belayer, climber, bolts = helper_create_mock_entities()
    rope = Rope(specifics=(100.0, 50.0), belayer=belayer, climber=climber, bolts=bolts, slack=0.0)

    # Move climber to create stretch s = 2.0m
    climber.state = [0.0, 6.0, 0.0, 0.0]

    energy = rope.elastic_energy()
    # Expected: 0.5*100.0*(2.0^2) + 0.25*50.0*(2.0^4) = 200.0 + 200.0 = 400.0 J
    expected = 400.0

    assert np.all(np.isclose(energy, expected, atol=1e-7)), (
        f"Elastic energy calculation failed! Got {energy}, expected {expected}"
    )