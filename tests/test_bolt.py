import numpy as np
from unittest.mock import Mock, patch
from rope_simul.bolt import Bolt
from rope_simul.wall import Wall
from rope_simul.config import scale, Oy, cw, ch


def test_bolt_positions_with_wall():

    # Wall at inclination=0 (vertical): origin = (0, Oy/scale), length = ch/scale
    wall = Wall(inclination=0)

    assert np.isclose(wall.length, ch/scale, atol=1e-7), (
        f"Wall length miscalculated! Got {wall.length}, expected {ch/scale}"
    )

    # Generate bolts at -0.25 * wall.length and 0.25 * wall.length
    b1 = Bolt(wall, -0.25 * wall.length)
    b2 = Bolt(wall, 0.25 * wall.length)

    # Expected pos 1: (0.0, 5.0 - 2.5) = (0.0, 2.5)
    # Expected pos 2: (0.0, 5.0 + 2.5) = (0.0, 7.5)
    pos1 = b1.pos()
    pos2 = b2.pos()

    expected1 = np.array([0.0, wall.origin[1]-(0.25*wall.length)])
    expected2 = np.array([0.0, wall.origin[1]+(0.25*wall.length)])

    assert np.all(np.isclose(pos1, expected1, atol=1e-7)), (
        f"First bolt position failed! Got {pos1}, expected {expected1}"
    )
    assert np.all(np.isclose(pos2, expected2, atol=1e-7)), (
        f"Second bolt position failed! Got {pos2}, expected {expected2}"
    )


def test_pos_delegation_mock_wall():
    # Verify that Bolt.pos() delegates distance queries directly to wall.point_on
    mock_wall = Mock()
    mock_wall.point_on.return_value = (1.5, 3.5)

    bolt = Bolt(mock_wall, distance=2.0)
    position = bolt.pos()
    expected = np.array([1.5, 3.5])

    mock_wall.point_on.assert_called_once_with(2.0)
    assert np.all(np.isclose(position, expected, atol=1e-7)), (
        f"Bolt pos() delegation failed! Got {position}, expected {expected}"
    )


def test_draw():
    # Verify canvas drawing calls with pixel transformation and radius
    mock_canvas = Mock()
    mock_wall = Mock()
    mock_wall.point_on.return_value = (2.0, 4.0)

    # Mock conversion function mapping meters (x, y) -> pixels (x*10, y*10)
    def mock_meter2pix(pos):
        return pos[0] * 10, pos[1] * 10

    bolt = Bolt(mock_wall, distance=3.0)
    bolt.draw(mock_canvas, meter2pix=mock_meter2pix, bolt_rad=5, color='blue')

    # Pixel center is (20.0, 40.0). Radius = 5 -> bounding box (15.0, 35.0, 25.0, 45.0)
    mock_canvas.create_oval.assert_called_once_with(15.0, 35.0, 25.0, 45.0, fill='blue')

    assert mock_canvas.create_oval.call_count == 1, (
        f"create_oval was called {mock_canvas.create_oval.call_count} times, expected exactly 1."
    )