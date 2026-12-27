"""legs_l/bl.sh --python legs_l/try_drape.py -- bend fold weight steps: a grey picture of the harvest cloth"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from legs3 import *  # noqa
import legs3
V = (gear_paths.WORK + "/legs_view/"); A = [float(x) for x in sys.argv[sys.argv.index("--") + 1:]]; begin(V + "try", "legs"); D = dict(bend=A[0], fold=A[1], weight=A[2], steps=int(A[3]))
drape(.44, long=((.40, 0), (.455, .10), (.50, .22), (.56, .13), (.64, .17), (.76, .08), (.90, .03)), wide=((.43, 0), (.50, .12), (.60, .17), (.75, .12), (.86, 0)), room=((.44, .004), (.47, .014), (.50, .022), (.62, .026), (.74, .022), (.80, .014), (.88, .007), (.96, .002), (1.05, .0006)), bands=((.478, .008, .0022),), **D)
S.body.modifiers.clear(); bpy.context.scene.world = bpy.data.worlds.new("w"); plain(S.body, (.4, .35, .28)); light(); bpy.context.scene.render.engine = "CYCLES"; bpy.context.scene.cycles.samples = 16
shoot([(V + "try/t_%s_%s.png" % ("_".join("%g" % a for a in A), n), d) for n, d in (("front", (.3, -1, .1)), ("tq", (-1, -.6, .1)), ("back", (.4, 1, .1)))], (0, .02, .66), 2.6, 600)
