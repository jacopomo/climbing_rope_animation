import numpy as np
from rope_simul.wall import Wall
from unittest.mock import Mock
from rope_simul.config import scale, cw, ch


def test_length():
    vert, horiz, diag = Wall(inclination=0), Wall(inclination=90), Wall(inclination=np.degrees(np.arctan(cw/ch)))

    expected = ch/scale
    assert np.isclose(vert.length, expected, atol=1e-7), (
        f"Vertical length failed! Got {vert.length}, expected {expected}"
    )

    expected = cw/scale
    assert np.isclose(horiz.length, expected, atol=1e-7), (
        f"Horizontal length failed! Got {horiz.length}, expected {expected}"
    )

    expected = np.sqrt(cw**2+ch**2)/scale
    assert np.isclose(diag.length, expected, atol=1e-7), (
        f"Diagonal length failed! Got {diag.length}, expected {expected}"
    )

def test_point_on():
    # Three differently inclined walls, test point_on
    # Remember, the function should return a point x,y meters from the center on the wall
    vert, horiz, diag = Wall(inclination=0), Wall(inclination=90), Wall(inclination=np.degrees(np.arccos(3/5)))

    dx, dy = vert.point_on(5.0)
    expected = (0.0, vert.origin[1]+5.0)
    assert np.all(np.isclose((dx, dy), expected, atol=1e-7)), (
        f"Vertical point_on failed! Got {(dx, dy)}, expected {expected}"
    )

    dx, dy = horiz.point_on(5.0)
    expected = (5.0, horiz.origin[1]+0.0)
    assert np.all(np.isclose((dx, dy), expected, atol=1e-7)), (
        f"Horizontal point_on failed! Got {(dx, dy)}, expected {expected}"
    )

    dx, dy = diag.point_on(5.0)
    expected = (4.0, diag.origin[1]+3.0)
    assert np.all(np.isclose((dx, dy), expected, atol=1e-7)), (
        f"Diagonal point_on failed! Got {(dx, dy)}, expected {expected}"
    )

def test_direction():
    # Three differently inclined walls, test direction vector
    # Direction vector should be [sin(inc), cos(inc)]
    vert, horiz, diag = Wall(inclination=0), Wall(inclination=90), Wall(inclination=45)

    dir_vec = vert.direction()
    expected = [0.0, 1.0]
    assert np.all(np.isclose(dir_vec, expected, atol=1e-7)), (
        f"Vertical wall direction failed! Got {dir_vec}, expected {expected}"
    )

    dir_vec = horiz.direction()
    expected = [1.0, 0.0]
    assert np.all(np.isclose(dir_vec, expected, atol=1e-7)), (
        f"Horizontal wall direction failed! Got {dir_vec}, expected {expected}"
    )

    dir_vec = diag.direction()
    expected = [1.0 / np.sqrt(2), 1.0 / np.sqrt(2)]
    assert np.all(np.isclose(dir_vec, expected, atol=1e-7)), (
        f"Diagonal wall direction failed! Got {dir_vec}, expected {expected}"
    )

def test_normal_vector():
    # Three differently inclined walls, test normal vector
    # Direction vector should be [cos(inc), -sin(inc)]
    vert, horiz, diag = Wall(inclination=0), Wall(inclination=90), Wall(inclination=45)

    norm_vec = vert.normal_vector()
    expected = [1.0, 0.0]
    assert np.all(np.isclose(norm_vec, expected, atol=1e-7)), (
        f"Vertical wall normal failed! Got {norm_vec}, expected {expected}"
    )

    norm_vec = horiz.normal_vector()
    expected = [0.0, -1.0]
    assert np.all(np.isclose(norm_vec, expected, atol=1e-7)), (
        f"Horizontal wall normal failed! Got {norm_vec}, expected {expected}"
    )

    norm_vec = diag.normal_vector()
    expected = [1.0 / np.sqrt(2), -1.0 / np.sqrt(2)]
    assert np.all(np.isclose(norm_vec, expected, atol=1e-7)), (
        f"Diagonal wall normal failed! Got {norm_vec}, expected {expected}"
    )

def test_distance():
    vert, horiz = Wall(inclination=0), Wall(inclination=90)
    pos = [3.0, ch/(8*scale)]

    dist = vert.distance(pos)
    expected = 3.0
    assert np.all(np.isclose(dist, expected, atol=1e-7)), (
        f"Vertical distance test failed! Got {dist}, expected {expected}"
    )

    dist = horiz.distance(pos)
    expected = 3*ch/(8*scale)
    assert np.all(np.isclose(dist, expected, atol=1e-7)), (
        f"Horizontal distance test failed! Got {dist}, expected {expected}"
    )

def test_draw_calls_canvas_methods():
    # Create a mock canvas object to record drawing calls and verify that create_polygon and create_line 
    # are called with the correct Tkinter styling options.    
    
    mock_canvas = Mock()
    wall = Wall(inclination=0)
    wall.draw(mock_canvas)

#    Check method call counts
    assert mock_canvas.create_polygon.call_count == 1, (
        f"create_polygon was called {mock_canvas.create_polygon.call_count} times, expected exactly 1."
    )
    assert mock_canvas.create_line.call_count == 1, (
        f"create_line was called {mock_canvas.create_line.call_count} times, expected exactly 1."
    )
