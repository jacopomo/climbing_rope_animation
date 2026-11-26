from types import SimpleNamespace

import pytest

from rope_simul.animation import Simulation
from rope_simul.utils import meter2pix


def _simulation():
    simulation = Simulation.__new__(Simulation)
    simulation.run_motion = False
    simulation.climber = SimpleNamespace(
        state=[0.0, 3.0, 1.0, 2.0], rad=15, grabbed=False
    )
    simulation.belayer = SimpleNamespace(
        state=[-1.0, 0.2, 3.0, 4.0], rad=15, grabbed=False
    )
    simulation.update_graphics = lambda: None
    return simulation


def test_belayer_drag_release_then_climber_drag():
    simulation = _simulation()

    bx, by = meter2pix(simulation.belayer.state[:2])
    simulation.on_grab(SimpleNamespace(x=bx, y=by))
    simulation.on_drag(SimpleNamespace(x=bx + 40, y=by - 25))

    assert simulation.belayer.state[:2] == pytest.approx([-0.6, 0.45])
    assert simulation.belayer.grabbed
    assert not simulation.climber.grabbed

    simulation.on_release(SimpleNamespace())

    assert simulation.belayer.state[2:] == [0.0, 0.0]
    assert not simulation.belayer.grabbed

    cx, cy = meter2pix(simulation.climber.state[:2])
    simulation.on_grab(SimpleNamespace(x=cx, y=cy))
    simulation.on_drag(SimpleNamespace(x=cx + 20, y=cy + 15))

    assert simulation.climber.state[:2] == pytest.approx([0.2, 2.85])
