from rope_simul.utils import meter2pix
from rope_simul.config import scale, Ox, cw, ch

def test_single_point_conversions():
    """Test standard 2D point conversions [x, y]."""
    # Origin
    assert meter2pix([0, 0]) == [Ox, ch]

    # Bottom-left corner
    assert meter2pix([-Ox/scale, 0]) == [0, ch]

    # Bottom-right corner
    assert meter2pix([Ox/scale, 0]) == [cw, ch]

    # Top-left corner
    assert meter2pix([-Ox/scale, ch/scale]) == [0, 0]

    # Top-right corner
    assert meter2pix([Ox/scale, ch/scale]) == [cw, 0]


def test_flattened_multiple_points():
    """Test passing a flat list containing multiple points [x1, y1, x2, y2]."""
    input_coords = [-Ox/scale, 0, Ox/scale, ch/scale]
    expected_output = [0, ch, cw, 0]
    assert meter2pix(input_coords) == expected_output
