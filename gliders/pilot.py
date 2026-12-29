"""The player while gliding (export_player): joints and body over the game's glide loop, in the space of gamepose.py."""
import json, os, sys, glob
import numpy as np
import gamepose as g
PH = g.rm.load_record(os.path.join(g.gear_paths.DUMPS, "model_survey/hierarchies/87b29df6-6518-43ef-9298-e3f85a6204b9.json")); START, LOOP = "a1a1d0cc-2587-4464-bb67-8ea7406a6d10", "fc871c9a-37af-4585-ae27-a578711de099"
def posed(c, f): rest, _ = g.ow.rest_of(PH); return g.mats([list(x) for x in g.ja.sample(g.rm.load_record(g.X + "_player/player/clips/%s.json" % c), f, rest)], PH["jointParentIndices"])
if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True); rest = np.linalg.inv(g.binds(PH)); print(len(PH["skinToJointMatrices"]), PH["jointCount"])
    R = rest[:, :3, 3]; P0, P30, S0 = posed(LOOP, 0)[:, :3, 3], posed(LOOP, 30)[:, :3, 3], posed(START, 0)[:, :3, 3]
    for j in range(PH["jointCount"]):
        if abs(R[j, 0]) > .3 and R[j, 1] > .6 or R[j, 1] > 1.2 or j < 12: print(j, PH["jointParentIndices"][j], "rest", R[j], "loop0", P0[j], "loop30", P30[j], "start0", S0[j])
