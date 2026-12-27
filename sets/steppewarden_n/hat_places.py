"""where the new hat's things are painted (u0, v0, u1, v1; v from below), in the right half of the source picture; the left half is the present hat's picture"""
import math
FELT, BAND = (0, .36, 1, 1), (0, .25, 1, .345)
FUR, TUFT, RED_, OCHRE_, CREAM_, DARK_ = (0, 0, .30, .24), (.31, 0, .42, .24), (.43, 0, .50, .115), (.51, 0, .58, .115), (.43, .125, .50, .24), (.51, .125, .58, .24); PLUME, BRONZE, HAIR = (.59, 0, .71, .24), (.72, 0, .84, .24), (.85, 0, .995, .24)
ALL = dict(FELT=FELT, BAND=BAND, FUR=FUR, TUFT=TUFT, RED_=RED_, OCHRE_=OCHRE_, CREAM_=CREAM_, DARK_=DARK_, PLUME=PLUME, BRONZE=BRONZE, HAIR=HAIR)
KINDS = dict(FELT="felt", BAND="cloth", FUR="pelt", TUFT="pelt", RED_="thread", OCHRE_="thread", CREAM_="thread", DARK_="thread", PLUME="plume", BRONZE="rim", HAIR="pelt")
# the crown's outline: (radius, height) from the tip down, metres; the felt's v runs with the height from VLOW at the bottom edge to 1 at the tip
CROWN = [(0, .262), (.0075, .260), (.0145, .252), (.0245, .236), (.0385, .212), (.0565, .182), (.0765, .150), (.0945, .118), (.1090, .086), (.1200, .054), (.1277, .024), (.1310, .000), (.1310, -.014)]
