import numpy as np
from . import config
from . import utils

class Wall:
    def __init__(self, inclination):
        '''
        Parameter: inclination in degrees relative to the vertical
        '''
        self.inclination = inclination

        origin_y = config.Oy/config.scale
        self.origin = (0, origin_y) # m 

        if np.isclose(np.cos(np.radians(self.inclination)), 0, atol=1e-7):
            self.length = config.cw / config.scale
        else:
            self.length = 2 * origin_y / np.cos(np.radians(self.inclination))

    def point_on(self, distance):
        '''
        Returns the x and y coordinates, in meters, of a point "distance" meters
        away from the origin of the wall
        '''
        theta = np.radians(self.inclination)
        dx = distance * np.sin(theta)
        dy = distance * np.cos(theta)
        return dx + self.origin[0], dy + self.origin[1]
  
    def direction(self):
        theta = np.radians(self.inclination)
        return np.array([np.sin(theta), np.cos(theta)])
  
    def normal_vector(self):
        theta = np.radians(self.inclination)
        return np.array([np.cos(theta), -np.sin(theta)])

    def distance(self, pos):
        '''
        Distance from a point to the nearest point on the line.
        Positive values indicate points on the normal vector side.
        '''
        # Shift position relative to the wall's origin before projecting onto normal
        rel_pos = np.array(pos) - np.array(self.origin)
        return np.dot(rel_pos, self.normal_vector())
  
    def draw(self, canvas):
        '''
        Draws the wall on the canvas
        '''
        # Diagonal of the frame in meters
        d = config.diag/config.scale
        # Point in meters to convert to to pixels (for sure outside of the frame)
        x1, y1 = utils.meter2pix(self.point_on(-d))
        x2, y2 = utils.meter2pix(self.point_on(d))
        
        normal = self.normal_vector()
        dx = -normal[0] * config.diag
        dy = normal[1] * config.diag
        x3, y3 = x2 + dx, y2 + dy
        x4, y4 = x1 + dx, y1 + dy
        canvas.create_polygon(x1, y1, x2, y2, x3, y3, x4, y4,
                            fill='#8B4513', stipple='gray25', outline='black')
        canvas.create_line(x1, y1, x2, y2, fill='black', width=2)