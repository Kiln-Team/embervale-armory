"""The ice shield's outline, its pane and what lies in it; read by the shape (icewall.py) and by the painter"""
import numpy as np
CY, CZ, HW, HH = .150, -.12, .325, .570
wd = lambda k: np.interp(k, [0, .10, .22, .60, .82, 1], [.30, .62, .86, 1.0, .92, .66])
PANE = [(-.30, .690), (.33, .700), (.60, .44), (.62, -.06), (.36, -.385), (-.34, -.375), (-.61, -.08), (-.63, .42)]
SPINE = [(-.030, .165), (-.062, .118), (-.105, .040), (-.118, -.060), (-.085, -.155), (-.010, -.205), (.068, -.180), (.105, -.105), (.090, -.030), (.040, .010), (.000, -.020), (.006, -.070)]      # the serpent's back, metres from (CY, CZ + .05): head first
