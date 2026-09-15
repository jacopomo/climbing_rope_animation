import numpy as np

class Bolt:
    def __init__(self, wall, distance):
        self.wall = wall
        self.distance = distance

    def pos(self):
        '''
        Returns (x,y) coordinate in meters of bolt position
        '''
        # return (x,y) in meters
        return np.array(self.wall.point_on(self.distance))

    def draw(self, canvas, meter2pix, bolt_rad, color='black'):
        x, y = meter2pix(self.pos())
        canvas.create_oval(x-bolt_rad, y-bolt_rad, x+bolt_rad, y+bolt_rad, fill=color)
