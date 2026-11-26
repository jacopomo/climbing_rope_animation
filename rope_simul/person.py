import numpy as np

from . import config

class Person:
    def __init__(self, state=None, rad=0.0, mass=0.0, bolt=None, grabbed=False):
        self.rad = rad  # pixels
        self.mass = mass # kg
        self.bolt = bolt
        self.grabbed = grabbed
        if state is None:
            self.state = [0.0, 0.0, 0.0, 0.0] # [x, y, vx, vy] in m or m/s
        else:
            self.state = state
        if self.bolt is None:
            raise ValueError('Person has no bolt attached')

    def initialize_on_wall(self, wall, dist):
        '''
        Initializes the person on the wall a certain distance from their bolt (m)
        '''
        x = self.bolt.pos()[0] + (dist*wall.direction()[0]) + wall.normal_vector()[0] * (1.01 * self.rad / config.scale)
        y = self.bolt.pos()[1] + (dist*wall.direction()[1]) + wall.normal_vector()[1] * (1.01 * self.rad / config.scale)
        self.state = [x, y, 0.0, 0.0]

    def initialize_on_floor(self): #Still missing bottom of the wall functionality
        '''
        Initializes the person on the floor directly below their bolt
        '''
        x = self.bolt.pos()[0]
        y = self.rad / config.scale
        self.state = [x, y, 0.0, 0.0]

    def collision(self, wall, prev_pos):
        pos = np.array(self.state[:2])
        vel = np.array(self.state[2:])
        d_signed = wall.distance(pos)
        radius_m = self.rad / config.scale

        penetration = radius_m - d_signed
        if penetration > 0.0:
            d_prev = wall.distance(np.array(prev_pos))
            # fraction of the step at which the surface was crossed
            denom = d_prev - d_signed
            alpha = (d_prev - radius_m) / denom if abs(denom) > 1e-9 else 1.0
            alpha = np.clip(alpha, 0.0, 1.0)
            # Go forward that fraction of a step from the previous one
            contact_pos = np.array(prev_pos) + alpha * (pos - np.array(prev_pos))
            
            normal = wall.normal_vector()
            vel_n = np.dot(vel, normal)
            if vel_n < 0:
                e = np.sqrt(0.2) # 80% energy dissipated on bounce
                vel_post = vel - (1 + e) * vel_n * normal
                self.state[2], self.state[3] = vel_post
            self.state[0], self.state[1] = contact_pos + normal * 1e-4

        # Floor collision (horizontal floor at the bottom of canvas)
        floor_y = 0.0
        # recompute pos/vel because wall collision may have modified state
        pos = np.array(self.state[:2])
        vel = np.array(self.state[2:])
        d_floor = pos[1] - floor_y
        penetration_floor = radius_m - d_floor
        if penetration_floor > 0.0:
            # fraction of the step at which the floor was crossed
            d_prev_floor = prev_pos[1] - floor_y
            denom = d_prev_floor - d_floor
            alpha = (d_prev_floor - radius_m) / denom if abs(denom) > 1e-9 else 1.0
            alpha = np.clip(alpha, 0.0, 1.0)
            # Go forward that fraction of a step from the previous one
            contact_pos = np.array(prev_pos) + alpha * (pos - np.array(prev_pos))

            normal = np.array([0.0, 1.0])
            vel_n = np.dot(vel, normal)
            if vel_n < 0:
                e_floor = np.sqrt(0.01) # 99% energy dissipated on bounce
                vel_post = vel - (1 + e_floor) * vel_n * normal
                self.state[2], self.state[3] = vel_post
            self.state[0], self.state[1] = contact_pos + normal * 1e-4
