"""paint3.py for the helm with the bigger face (make3.py): python duskswallow/paint4.py <src> helm <dst>. The red of the throat lies under and beside the beak, the mask a little less black so that its shape is seen, the beak dark horn."""
import os
ME = os.path.dirname(os.path.abspath(__file__)); T4 = open(os.path.join(ME, "paint3.py"), encoding="utf8").read()
for old, new in (("(cz_ > 1.640) & (top_ < 1.775) & (ac < .50 + .55 * st(cz_, 1.64, 1.72))", "(cz_ > 1.616 + .010 * (own3 - .5)) & (top_ < 1.775) & (ac < .56 + .54 * st(cz_, 1.61, 1.70))"),
    ("A3(.30, .34, .46), 1 - inr(\"BEAK\")", "A3(.40, .44, .56), 1 - inr(\"BEAK\")"), ("A3(.42, .40, .40), inr(\"BEAK\")", "A3(.66, .60, .56), inr(\"BEAK\")")): assert T4.count(old) == 1, old; T4 = T4.replace(old, new)
__file__ = os.path.join(ME, "paint3.py"); exec(compile(T4, __file__, "exec"))
