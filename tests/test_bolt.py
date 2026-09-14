""" import numpy as np
from unittest.mock import Mock, patch
from rope_simul.bolt import Bolt


def test_pos():
    # Test that Bolt.pos() delegates to wall.point_on() and returns a numpy array
    mock_wall = Mock()
    mock_wall.point_on.return_value = (3.0, 4.0)

    bolt = Bolt(wall=mock_wall, distance=5.0)
    position = bolt.pos()
    expected = np.array([3.0, 4.0])

    mock_wall.point_on.assert_called_once_with(5.0)
    assert np.all(np.isclose(position, expected, atol=1e-7)), (
        f"Bolt pos() failed! Got {position}, expected {expected}"
    )


def test_draw():
    # Create a mock canvas object to record drawing calls and verify create_oval arguments.
    mock_canvas = Mock()
    mock_wall = Mock()
    mock_wall.point_on.return_value = (2.0, 5.0)

    # Dummy coordinate conversion: maps meters directly to pixels (1:1)
    def dummy_meter2pix(pos):
        return pos[0] * 100, pos[1] * 10

    bolt = Bolt(wall=mock_wall, distance=5.0)
    bolt.draw(mock_canvas, meter2pix=dummy_meter2pix, bolt_rad=4, color='red')

    # Expected pixel center is (20, 50). Radius is 4 -> bounding box (16, 46, 24, 54)
    mock_canvas.create_oval.assert_called_once_with(16.0, 46.0, 24.0, 54.0, fill='red')

    assert mock_canvas.create_oval.call_count == 1, (
        f"create_oval was called {mock_canvas.create_oval.call_count} times, expected exactly 1."
    )


@patch('rope_simul.bolt.config')
def test_generate_standard_margin(mock_config):
    # Set canvas dimensions in mock config
    mock_config.cw = 800
    mock_config.ch = 600
    mock_config.scale = 100.0  # 1m = 10px
    mock_config.Ox = 400
    mock_config.Oy = 300

    # Vertical wall direction vector pointing straight up [0, 1]
    mock_wall = Mock()
    mock_wall.direction.return_value = np.array([0.0, 1.0])

    bolts = Bolt.generate(wall=mock_wall, margin=1.0)

    assert len(bolts) == 2, f"Expected 2 bolts generated, got {len(bolts)}"
    assert isinstance(bolts[0], Bolt), "Generated elements should be Bolt instances"

    # min_proj = -3.0, max_proj = 3.0. With margin 1.0: distances should be -2.0 and 2.0
    expected_d1 = -2.0
    expected_d2 = 2.0

    assert np.isclose(bolts[0].dist, expected_d1, atol=1e-7), (
        f"First bolt distance failed! Got {bolts[0].dist}, expected {expected_d1}"
    )
    assert np.isclose(bolts[1].dist, expected_d2, atol=1e-7), (
        f"Second bolt distance failed! Got {bolts[1].dist}, expected {expected_d2}"
    )


@patch('rope_simul.bolt.config')
def test_generate_large_margin_fallback(mock_config):
    # Test fallback path when margin is too large for canvas span (max_proj - min_proj <= 2*margin)
    mock_config.cw = 200
    mock_config.ch = 200
    mock_config.scale = 100.0
    mock_config.Ox = 100
    mock_config.Oy = 100

    mock_wall = Mock()
    mock_wall.direction.return_value = np.array([0.0, 1.0])

    # Canvas span is [-1.0, 1.0] (total projection span = 2.0). Margin = 2.0 triggers fallback.
    bolts = Bolt.generate(wall=mock_wall, margin=2.0)

    assert len(bolts) == 2, f"Expected 2 bolts in fallback, got {len(bolts)}"

    # Midpoint of projection [-1.0, 1.0] is 0.0
    expected_mid = 0.0

    assert np.isclose(bolts[0].dist, expected_mid, atol=1e-7), (
        f"Fallback bolt 1 distance failed! Got {bolts[0].dist}, expected {expected_mid}"
    )
    assert np.isclose(bolts[1].dist, expected_mid, atol=1e-7), (
        f"Fallback bolt 2 distance failed! Got {bolts[1].dist}, expected {expected_mid}"
    ) """