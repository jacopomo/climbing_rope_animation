"""
Global Configuration and Shared State
"""
import numpy as np

L = 1.0                 # Slack in meters
inclination = 15        # Inclination in degrees

ButtWidth = 9
cw, ch = 1000, 600
Ox, Oy = cw // 2, ch // 2
diag = np.sqrt((cw)**2 + (ch)**2)

bolt_rad = 4            # Bolt radius
rad = 15                # Bob radius
bColor = 'blue'         # Belayer color
cColor = 'red'          # Climber color

scale = 100.0           # Pixels per meter
tau = 30                # Screen refresh time in ms (fps = 1000/tau)
dt = 0.03               # Simulated time per frame (set to tau/1000 for real-time)

m = 80                  # Mass in kg
w1 = 8.6                # s^-1
w3 = 4.5                # m^-2 * s^-1
delta = 8.6             # s^-1
eta = 0.25              # kg/m
g = 9.8

mu_bolt = 0.2
capstan_v_eps = 0.01

k1 = m * w1**2          # N * m^-1
k3 = m * w3**2          # N * m^-3

x = y = vx = vy = 0.0
inputs = [x, y, vx, vy, L, k1, k3, m, delta, scale, dt, tau]