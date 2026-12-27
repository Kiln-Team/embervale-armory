"""How high the tar stands round the leg (metres), for the shape and the paint alike"""
import numpy as np


def tar(a): return .612 + .010 * np.sin(a + .6) + .007 * np.sin(3 * a + 1) + .005 * np.sin(7 * a + 2) + .003 * np.sin(13 * a)
