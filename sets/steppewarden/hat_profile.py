"""The Steppe Warden's hat from the middle of the crown to under the brim: radius, height in metres"""
import numpy as np
P = np.array([(0, .168), (.022, .166), (.050, .150), (.078, .118), (.098, .078), (.112, .040), (.124, .016), (.142, .004), (.180, -.006), (.225, -.018), (.270, -.034), (.306, -.050), (.313, -.056), (.306, -.058), (.270, -.043), (.225, -.027), (.180, -.015), (.130, -.006)])
_s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; LENGTH = float(_s[-1]); EDGE = float(_s[12] / LENGTH)


def at(t):
    f = np.linspace(0, LENGTH, 400); w = np.hanning(15); w /= w.sum(); o = [np.interp(np.asarray(t) * LENGTH, f, np.convolve(np.pad(np.interp(f, _s, P[:, k]), 7, "edge"), w, "valid")) for k in (0, 1)]; return np.maximum(o[0], 0), o[1]
