"""Swinging parts drawn anew: the same hanging points, lengths, joints and feel as the finished weapon's; hung(folder, piece) opens the list, soft.swing(...) lays one down, done_(folder, piece) saves both"""
from more import *  # noqa
import kit3 as k3, soft
def hung(folder, piece): S.dir, S.piece = os.path.join(SETS, folder, "shape"), piece; [os.makedirs(os.path.join(S.dir, d), exist_ok=True) for d in ("work", "glb")]
def done_(folder, piece): soft.save_weapon(); save(os.path.join(SETS, folder, "shape"), piece)
