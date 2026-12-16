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
