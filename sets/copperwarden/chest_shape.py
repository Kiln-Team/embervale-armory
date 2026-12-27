"""Atlas places of the Harvest Warden's shirt and apron (u0, v0, u1, v1), v from the bottom."""
TORSO, SLEEVE_L, SLEEVE_R = (0, .5, .60, 1), (.61, .755, 1, 1), (.61, .5, 1, .745)
APRON, STRAP, ROPE = (0, 0, .44, .49), (.45, 0, .60, .49), (.62, .42, 1, .49)
POUCH, IRON, WOOD, WHEAT, STRAND = (.62, .02, .86, .30), (.62, .32, .78, .41), (.80, .32, 1, .41), (.88, .16, .99, .30), (.88, .02, .99, .14)
PLACES = dict(ROPE=ROPE, IRON=IRON, WHEAT=WHEAT, STRAND=STRAND)
