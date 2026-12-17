# Climbing Rope Animation

A graphical, real-time simulation of a climber, belayer, two anchor bolts, and a nonlinear elastic rope on an inclined wall.

The climber and belayer are represented as two masses. The simulation includes gravity, quadratic air drag, rope elasticity and damping, friction at the bolts, wall and floor collisions, and configurable system parameters.

## Features

- Interactive Tkinter animation with a configurable wall inclination
- Cubic-elastic rope model with damping
- Capstan friction at both bolts
- Collision handling for the climber and belayer
- Live measurements for maximum rope force on each person and maximum climber fall
- Editable simulation parameters in the control panel

## Requirements

- Python 3
- NumPy
- SciPy
- Tkinter

Tkinter is included with most standard Python installations. On Linux distributions where it is not included, install the distribution-specific `python3-tk` package.

## Installation

Clone the repository and install the Python dependencies:

```bash
python -m pip install numpy scipy pytest
```

## Running the Simulation

From the repository root, run:

```bash
python main.py
```

The wall inclination can be changed from the command line:

```bash
python main.py --deg 45
```

Use `python main.py --help` to see the available command-line options.

### Controls

- **Start / Stop**: Run or pause the simulation.
- **Restart**: Restore the initial state and parameter values.
- **Exit**: Close the application.
- Drag either person with the mouse while the simulation is paused to reposition it.
- Press **Enter** in a parameter field to apply a changed value.

The control panel exposes positions and velocities, rope slack, both masses, the time step, and the screen refresh interval.

## Configuration

Default parameters are defined in `rope_simul/config.py`, including:

- Wall and canvas geometry
- Climber and belayer masses
- Rope stiffness coefficients
- Rope damping
- Air drag
- Bolt friction
- Time step and refresh interval

For example, the default wall inclination is 20 degrees. It can be overridden on the command line or by changing `config.inclination`.

## Physics Model

The rope path is modeled as the sum of the belayer-to-bottom-bolt, bottom-to-top-bolt, and top-bolt-to-climber segments. Rope tension acts only when the rope is stretched and is calculated from a linear and cubic elastic term together with damping:

```text
T = k1 * extension + k3 * extension^3 + damping
```

At each bolt, capstan friction modifies the tension on the two sides according to the rope wrap angle and slip direction.

## Tests

Run the test suite from the repository root:

```bash
python -m pytest
```

## License

This project is licensed under the [GNU General Public License v3](LICENSE).
