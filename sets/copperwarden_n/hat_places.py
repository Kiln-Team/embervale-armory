"""where the new hat's things are painted (u0, v0, u1, v1; v from below), in the right half of the source picture; the left half is the present hat's picture"""
FELT, BAND, STRIP = (0, .36, 1, 1), (0, .25, 1, .345), (0, .172, 1, .24)
LEAVES = [(0, 0, .16, .16), (.17, 0, .33, .16), (.34, 0, .50, .16)]; COPPER_LEAF, HUSK, COPPER, THREAD = (.51, 0, .67, .16), (.68, 0, .78, .16), (.79, 0, .90, .16), (.91, 0, .995, .16)
ALL = dict(FELT=FELT, BAND=BAND, STRIP=STRIP, LEAF0=LEAVES[0], LEAF1=LEAVES[1], LEAF2=LEAVES[2], COPPER_LEAF=COPPER_LEAF, HUSK=HUSK, COPPER=COPPER, THREAD=THREAD)
KINDS = dict(FELT="felt", BAND="rim", STRIP="hide", LEAF0="leaf", LEAF1="leaf", LEAF2="leaf", COPPER_LEAF="rim", HUSK="leaf", COPPER="rim", THREAD="thread")
VEINS = 8                                                                      # pairs of side veins of a beech leaf
