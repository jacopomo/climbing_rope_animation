#!/usr/bin/env python3
import argparse

from rope_simul import Person, Bolt, Rope, Wall, Simulation
import rope_simul.config as config

parser = argparse.ArgumentParser()
parser.add_argument(
    '-d', '--deg',
    type=float,
    default=config.inclination,
    metavar='DEGREES',
    help='wall inclination in degrees (default: %(default)s)',
)
args = parser.parse_args()

rock = Wall(args.deg)
bolts = [Bolt(rock, -0.25*rock.length), Bolt(rock, 0.25*rock.length)]
bottom_bolt, top_bolt = bolts[0], bolts[-1]

rad, mass = config.rad, config.m
belayer = Person(rad=rad, mass=mass, bolt=bottom_bolt)
climber = Person(rad=rad, mass=mass, bolt=top_bolt)

belayer.initialize_on_floor()
climber.initialize_on_wall(rock, dist=1.0)

rope_specs = (config.k1, config.k3)
rope = Rope(rope_specs, belayer, climber, bolts=bolts, slack=0.0)

Simulation(belayer, climber, rope, rock).run()
