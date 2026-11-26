import numpy as np
from numpy.linalg import norm


class Rope:
  def __init__(self, specifics, belayer, climber, bolts, slack=0.0):
    self.k1, self.k3 = specifics
    self.belayer = belayer
    self.climber = climber
    self.bolts = bolts
    self.slack = slack

    # l0 is how much total rope is in the system at the start
    self.l0 = self.calculate_distance() + self.slack

  def calculate_distance(self):
    '''
    Calculates the distance as a piece-wise sum of:
    belayer - bottom bolt
    bottom bolt - top bolt
    top bolt - climber
    '''
    bottom = self.bolts[0].pos()
    top = self.bolts[-1].pos()
    return (norm(np.array(self.belayer.state[:2]) - bottom)
            + norm(top - bottom)
            + norm(np.array(self.climber.state[:2]) - top))
  