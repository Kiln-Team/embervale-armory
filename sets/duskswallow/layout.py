"""Where each material of the Dusk Swallow lies in its pictures (own places, put into kit3's lists), and what paint.py has to know about them."""
import json, os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
import places
SMALL = dict(S1=(.76, .84, 1, 1), S2=(.76, .68, 1, .82), S3=(.76, .54, .87, .66), COP=(.89, .54, 1, .66), S5=(.76, .42, .87, .52), PEARL=(.89, .42, 1, .52))
CHEST = dict(SMALL, TORSO=(0, .56, .44, 1), M1=(0, .02, .44, .54), M2=(.46, .56, .74, 1), S4=(.46, .02, .74, .54), SLEEVE_L=(.76, .02, .87, .40), SLEEVE_R=(.89, .02, 1, .40))
HEAD = dict(SMALL, M1=(0, .46, .74, 1), M2=(0, .02, .36, .44), S4=(.38, .02, .74, .44), BEAK=(.76, .02, 1, .40))
LIMB = dict(SMALL, L_A=(0, .52, .36, 1), L_B=(.38, .52, .74, 1), L_SOLE=(.76, .22, 1, .40), M1=(0, .02, .36, .50), M2=(.38, .28, .74, .50), S4=(.38, .02, .74, .26))
WEAPON = dict(SMALL, BLADE=(0, .02, .30, 1), M1=(.32, .52, .74, 1), M2=(.32, .02, .74, .50), S4=(.76, .02, 1, .40))
for old, new in ((places.CHEST, CHEST), (places.HEAD, HEAD), (places.LIMB, LIMB), (places.WEAPON, WEAPON)): old.clear(); old.update(new)
KINDS = dict(M1="metal", M2="metal", S1="rim", S2="metal", S3="hide", COP="metal", S5="glow", PEARL="bone", S4="cloth", BEAK="metal", TORSO="cloth", SLEEVE_L="cloth", SLEEVE_R="cloth", L_A="hide", L_B="hide", L_SOLE="hide", BLADE="metal")


def of(piece): return {k: tuple(v) for k, v in places.of(piece).items()}


def write(piece, folder):
    """work/<piece>_kinds.json, as fine/kinds.py would write it"""
    d = of(piece); k = dict(KINDS)
    if piece == "legs": k.update(L_A="cloth")
    os.makedirs(os.path.join(folder, "work"), exist_ok=True); json.dump({**{n: k[n] for n in d}, "_places": {n: list(v) for n, v in d.items()}}, open(os.path.join(folder, "work", piece + "_kinds.json"), "w"))


if __name__ == "__main__": [write(p, sys.argv[1]) for p in sys.argv[2:]]
