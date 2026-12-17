import time
from tkinter import *
import numpy as np
from scipy.integrate import odeint

from . import config
from .utils import meter2pix, circ, wrap_angle


class Simulation:
    def __init__(self, belayer, climber, rope, wall):
        self.belayer = belayer
        self.climber = climber
        self.rope = rope
        self.wall = wall

        self.run_motion = False
        self.n_iter = 0
        self.tcount = 0
        self.tt0 = time.time()
        self.t = [0.0, config.dt]
        self.max_force_climber = 0.0
        self.max_force_belayer = 0.0

        self.inputs = self.climber.state + self.belayer.state + [
            self.rope.slack,
            self.climber.mass,
            self.belayer.mass,
            config.dt,
            config.tau,
        ]
        self.initial_inputs = self.inputs.copy()

        self.root = Tk()
        self.root.title('Climbing Fall Simulation')
        self.build_ui()
        self.init_canvas_items()
        self.update_graphics()

    def build_ui(self):
        '''
        Builds the user interface for the simulation, including the canvas for drawing and the toolbar with buttons and entry fields.
        '''
        cw, ch = config.cw, config.ch

        self.canvas = Canvas(self.root, width=cw, height=ch, background='#ffffff')
        self.canvas.grid(row=0, column=0)
        self.canvas.bind('<Button-1>', self.on_grab)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)

        toolbar = Frame(self.root)
        toolbar.grid(row=0, column=1, sticky=N)
        toolbar.option_add('*Font', 'Helvetica 11')

        self.start_button = Button(toolbar, text='Start', command=self.start_stop, width=config.ButtWidth)
        self.start_button.grid(row=0, column=0, sticky=W)
        self.restart_button = Button(toolbar, text='Restart', command=self.restart, width=config.ButtWidth)
        self.restart_button.grid(row=0, column=1, sticky=W)
        self.exit_button = Button(toolbar, text='Exit', command=self.root.quit, width=config.ButtWidth)
        self.exit_button.grid(row=1, column=0, sticky=W)

        self.var_labels = [
            'x₀ climber (m)',
            'y₀ climber (m)',
            'vx₀ climber (m/s)',
            'vy₀ climber (m/s)',
            'x₀ belayer (m)',
            'y₀ belayer (m)',
            'vx₀ belayer (m/s)',
            'vy₀ belayer (m/s)',
            'Slack (m)',
            'Climber mass (kg)',
            'Belayer mass (kg)',
            'Time step (s)',
            'τ (ms)',
        ]

        self.var_entries = []
        row = 2
        for i, label_text in enumerate(self.var_labels):
            Label(toolbar, text=label_text).grid(row=row, column=0, sticky=W)
            entry = Entry(toolbar, bd=5, width=config.ButtWidth)
            entry.grid(row=row, column=1)
            entry.insert(0, f'{self.inputs[i]:.3f}')
            entry.bind('<Return>', lambda event, n=i: self.read_data(n))
            self.var_entries.append(entry)
            row += 1

        self.period_label = Label(toolbar, text='     ')
        Label(toolbar, text='Period').grid(row=row, column=0, sticky=W)
        self.period_label.grid(row=row, column=1, sticky=W)
        row += 1

        self.iter_label = Label(toolbar, text=f'{self.n_iter:d}')
        Label(toolbar, text='Iterations').grid(row=row, column=0, sticky=W)
        self.iter_label.grid(row=row, column=1, sticky=W)
        row += 1

        self.max_force_climber_label = Label(toolbar, text='0.000')
        Label(toolbar, text='Max climber force (kN)').grid(row=row, column=0, sticky=W)
        self.max_force_climber_label.grid(row=row, column=1, sticky=W)
        row += 1

        self.max_force_belayer_label = Label(toolbar, text='0.000')
        Label(toolbar, text='Max belayer force (kN)').grid(row=row, column=0, sticky=W)
        self.max_force_belayer_label.grid(row=row, column=1, sticky=W)
        row += 1

        self.max_fall_label = Label(toolbar, text='0.000')
        Label(toolbar, text='Max climber fall (m)').grid(row=row, column=0, sticky=W)
        self.max_fall_label.grid(row=row, column=1, sticky=W)

    def init_canvas_items(self):
        '''
        Initializes the canvas items for the rope, belayer, and climber.
        '''
        bolt_rad = config.bolt_rad
        self.wall.draw(self.canvas)

        # draw floor as horizontal line
        floor_y_px = meter2pix([0.0, 0.0])[1]
        self.canvas.create_line(0, floor_y_px, config.cw, floor_y_px, fill='black', width=2)

        for bolt in self.rope.bolts:
            bolt.draw(self.canvas, meter2pix, bolt_rad)

        rope_coords = [coord for point in self.rope_points() for coord in meter2pix(point)]
        self.rope_id = self.canvas.create_line(rope_coords, fill='green')
        self.belayer_id = self.canvas.create_oval(circ(self.belayer.state[:2], self.belayer.rad), fill=config.bColor)
        self.climber_id = self.canvas.create_oval(circ(self.climber.state[:2], self.climber.rad), fill=config.cColor)

    def start_stop(self):
        '''
        Starts or stops the simulation. When starting, disables all other buttons and entries.
        When stopping, re-enables all other buttons and entries.
        '''
        self.run_motion = not self.run_motion
        self.start_button.config(text='Stop' if self.run_motion else 'Start')
        # Disable all other buttons when animation is running
        state = DISABLED if self.run_motion else NORMAL
        for widget in [self.exit_button, self.restart_button] + self.var_entries:
            widget['state'] = state

    def restart(self):
        '''
        Restarts the simulation, resetting all parameters to their initial values and re-enabling all buttons and entries.
        '''
        self.run_motion = False

        self.inputs = self.initial_inputs.copy()
        for i, entry in enumerate(self.var_entries):
            entry['state'] = NORMAL
            entry.delete(0, END)
            entry.insert(0, f'{self.inputs[i]:.3f}')

        self.apply_inputs()

        self.n_iter = 0
        self.tcount = 0
        self.tt0 = time.time()
        self.iter_label.config(text=f'{self.n_iter:d}')
        self.update_graphics()

    def read_data(self, key):
        '''
        Reads the value from the specified entry widget and updates the corresponding input value.
        After updating the input value, it applies the changes to the simulation and updates the graphics.
        '''
        try:
            value = float(self.var_entries[key].get())
        except ValueError:
            return

        self.inputs[key] = value
        self.var_entries[key].delete(0, END)
        self.var_entries[key].insert(0, f'{value:.3f}')

        self.apply_inputs()
        self.update_graphics()

    def apply_inputs(self):
        '''
        Applies the current input values to the simulation parameters.
        '''
        self.climber.state = self.inputs[:4].copy()
        self.belayer.state = self.inputs[4:8].copy()
        self.climber.reset_max_fall()
        self.rope.slack = self.inputs[8]
        self.climber.mass = self.inputs[9]
        self.belayer.mass = self.inputs[10]
        config.dt = self.inputs[11]
        config.tau = int(self.inputs[12])
        self.t = [0.0, config.dt]
        self.rope.l0 = self.rope.calculate_distance() + self.rope.slack
        self.reset_max_forces()
        self.max_fall_label.config(text='0.000')

    def reset_max_forces(self):
        '''
        Resets the maximum forces recorded for both the climber and belayer to zero 
        and updates the corresponding labels in the UI.
        '''
        self.max_force_climber = 0.0
        self.max_force_belayer = 0.0
        self.max_force_climber_label.config(text='0.000')
        self.max_force_belayer_label.config(text='0.000')

    def record_max_forces(
        self, collision_impulse_belayer=None, collision_impulse_climber=None
    ):
        '''
        Records the maximum forces in kN experienced by the belayer and climber during the simulation step.
        It considers both smooth forces from acceleration and step-averaged collision forces.
        '''
        accels = self._dfdt(
            self.belayer.state + self.climber.state, self.t[-1]
        )
        force_belayer = (
            self.belayer.mass * np.linalg.norm(accels[2:4]) / 1000.0
        )
        force_climber = (
            self.climber.mass * np.linalg.norm(accels[6:8]) / 1000.0
        )
        dt = self.t[-1] - self.t[0]
        if collision_impulse_belayer is not None:
            force_belayer = max(
                force_belayer,
                np.linalg.norm(collision_impulse_belayer) / dt / 1000.0,
            )
        if collision_impulse_climber is not None:
            force_climber = max(
                force_climber,
                np.linalg.norm(collision_impulse_climber) / dt / 1000.0,
            )
        self.max_force_belayer = max(self.max_force_belayer, force_belayer)
        self.max_force_climber = max(self.max_force_climber, force_climber)
        self.max_force_belayer_label.config(
            text=f'{self.max_force_belayer:.3f}'
        )
        self.max_force_climber_label.config(
            text=f'{self.max_force_climber:.3f}'
        )

    def on_grab(self, event):
        '''
        Checks if the mouse click is within the radius of either the climber or belayer. 
        If so, sets the corresponding grabbed flag to True.
        '''
        # Only when the simulation is paused
        if self.run_motion:
            return
        self.climber.grabbed = False
        self.belayer.grabbed = False
        # x,y positions of climbers and belayers in pixels
        cx, cy = meter2pix(self.climber.state[:2])
        bx, by = meter2pix(self.belayer.state[:2])
        # Check if the click is within the radius of either person
        if np.hypot(event.x - cx, event.y - cy) < self.climber.rad:
            self.climber.grabbed = True
        elif np.hypot(event.x - bx, event.y - by) < self.belayer.rad:
            self.belayer.grabbed = True

    def on_drag(self, event):
        '''
        Updates the position of the grabbed person (climber or belayer) based on mouse movement.
        The new position is constrained within the canvas boundaries and converted from pixel to meter coordinates.
        '''
        if self.climber.grabbed:
            person = self.climber
        elif self.belayer.grabbed:
            person = self.belayer
        else:
            return
        # Constrain to the canvas boundaries and convert to meters
        x = (np.clip(event.x, person.rad, config.cw - person.rad) - config.Ox) / config.scale
        y = (config.ch - np.clip(event.y, person.rad, config.ch - person.rad)) / config.scale
        person.state[:2] = [x, y]
        self.update_graphics()

    def on_release(self, event):
        '''
        Releases the grabbed person (climber or belayer) when the mouse button is released.
        Resets their velocity to zero and updates the graphics.
        '''
        if self.climber.grabbed:
            person = self.climber
        elif self.belayer.grabbed:
            person = self.belayer
        else:
            return
        person.state[2:] = [0.0, 0.0]
        person.grabbed = False
        self.climber.reset_max_fall()
        self.max_fall_label.config(text='0.000')
        self.update_graphics()

    def _dfdt(self, state, t):
        '''
        Computes the derivatives of the state vector for the ODE solver. 
        The state vector consists of the positions and velocities of both the belayer and climber. 
        The function calculates the forces acting on each person, including gravity, air drag, and rope tension, 
        and returns their accelerations.
        '''
        # State is [b_x, b_y, b_vx, b_vy, c_x, c_y, c_vx, c_vy]
        pos_b = np.array(state[0:2])
        vel_b = np.array(state[2:4])
        pos_c = np.array(state[4:6])
        vel_c = np.array(state[6:8])

        bolt1_pos = self.belayer.bolt.pos()
        bolt2_pos = self.climber.bolt.pos()
        # Distance between the bolts
        d_bolts = np.linalg.norm(bolt2_pos - bolt1_pos)
        
        # Masses
        m_b = self.belayer.mass
        m_c = self.climber.mass

        # Person - bolt vectors
        dir_b = bolt1_pos - pos_b
        dir_c = bolt2_pos - pos_c
        # Person - bolt distance
        r_b = np.linalg.norm(dir_b)
        r_c = np.linalg.norm(dir_c)
        # Person - bolt versors
        ub = dir_b / r_b if r_b > 1e-6 else np.zeros(2)
        uc = dir_c / r_c if r_c > 1e-6 else np.zeros(2)

        # Versor that points from bottom to top bolt (wall direction)
        u_middle = self.wall.direction()                    

        # Radial velocities (positive = person moving toward its bolt)
        rdot_b = np.dot(ub, vel_b)
        rdot_c = np.dot(uc, vel_c)

        # Rope tension in the middle segment (positive or 0)
        s = r_b + d_bolts + r_c - self.rope.l0
        sdot = -(rdot_b + rdot_c)
        if s > 0.0:
            Tmag = self.rope.k1 * s + self.rope.k3 * s**3 + 2 * (m_b+m_c) * config.delta * max(sdot, 0.0)
        else:
            Tmag = 0.0

        # Capstan friction at first and last bolt:
        # Wrap (deflection) angles from the actual rope geometry
        theta_b = wrap_angle(ub, u_middle)      # Belayer - middle
        theta_c = wrap_angle(u_middle, -uc)     # Middle - climber

        # Rope slip speed through each bolt
        # Positive means rope moving belayer - climber
        v_slip_b = rdot_b   # Belayer moving toward bolt
        v_slip_c = -rdot_c  # Climber moving away from bolt
        # Both are positive if direction is belayer - bolt - climber
        sgn_b = np.tanh(v_slip_b / config.capstan_v_eps) 
        sgn_c = np.tanh(v_slip_c / config.capstan_v_eps)

        # T_leading = T_trailing * exp(mu*theta); the side the rope moves toward is higher
        # In the belayer - bolt - climber case the belayer gets the - and the climber the +
        T_b = Tmag * np.exp(-config.mu_bolt * theta_b * sgn_b)   # Tension on the belayer end
        T_c = Tmag * np.exp(+config.mu_bolt * theta_c * sgn_c)   # Tension on the climber end

        # Quadratic air drag
        vb_n = np.linalg.norm(vel_b)
        vc_n = np.linalg.norm(vel_c)
        air_b = -config.eta * vb_n * vel_b
        air_c = -config.eta * vc_n * vel_c

        # Total forces
        F_b = air_b + np.array([0.0, -m_b * config.g])
        F_c = air_c + np.array([0.0, -m_c * config.g])
        if Tmag != 0.0:
            F_b += T_b * ub
            F_c += T_c * uc

        a_b = F_b / m_b
        a_c = F_c / m_c

        return [vel_b[0], vel_b[1], a_b[0], a_b[1],
                vel_c[0], vel_c[1], a_c[0], a_c[1]]

    def step(self):
        '''
        Performs a single simulation step: integrates the equations of motion, checks for collisions, and updates the graphics.
        '''
        self.n_iter += 1

        # Store pre-integration positions for collision backtracking
        prev_belayer_pos = list(self.belayer.state[:2])
        prev_climber_pos = list(self.climber.state[:2])

        # Integrate with odeint
        combined = self.belayer.state + self.climber.state
        solution = odeint(self._dfdt, combined, self.t, rtol=1e-6, atol=1e-6, mxstep=5000,)
        new = solution[1].tolist()
        self.belayer.state = new[0:4]
        self.climber.state = new[4:8]

        # Collisions
        collision_impulse_climber = self.climber.collision(
            self.wall, prev_climber_pos
        )
        collision_impulse_belayer = self.belayer.collision(
            self.wall, prev_belayer_pos
        )

        max_fall = self.climber.update_max_fall()
        self.max_fall_label.config(text=f'{max_fall:.3f}')

        if self.n_iter % 20 == 0:
            self.iter_label.config(text=f'{self.n_iter:d}')

        self.record_max_forces(
            collision_impulse_belayer, collision_impulse_climber
        )
        self.update_graphics()

    def rope_points(self):
        '''
        Returns a list of points representing the rope's path from the belayer to the climber, including the positions of the bolts.
        '''
        points = [self.belayer.state[:2]]
        for bolt in self.rope.bolts:
            points.append(bolt.pos().tolist())
        points.append(self.climber.state[:2])
        return points

    def update_graphics(self):
        '''
        Updates the positions of the rope, belayer, and climber on the canvas based on their current states.
        '''
        # Converts each coordinate of the rope points from meters to pixels and flattens the list for the canvas line coordinates
        rope_coords = [coord for point in self.rope_points() for coord in meter2pix(point)]
        self.canvas.coords(self.rope_id, rope_coords)
        self.canvas.coords(self.belayer_id, circ(self.belayer.state[:2], self.belayer.rad))
        self.canvas.coords(self.climber_id, circ(self.climber.state[:2], self.climber.rad))
    
    def animate(self):
        '''
        Main animation loop that updates the simulation and graphics at regular intervals. 
        It checks if the simulation is running, performs a simulation step, updates the iteration count, 
        and schedules the next animation frame based on the configured time step.
        '''
        start_iter = time.time()
        if self.run_motion:
            self.step()

        self.tcount += 1
        if self.tcount % 20 == 0:
            now = time.time()
            self.period_label.config(text=f'{(now - self.tt0) * 50.0:8.3} ms')
            self.tt0 = now

        elapsed = int((time.time() - start_iter) * 1000.0)
        self.root.after(max(1, config.tau - elapsed), self.animate)

    def run(self):
        '''
        Starts the animation loop and enters the Tkinter main event loop.
        '''
        self.animate()
        self.root.mainloop()

