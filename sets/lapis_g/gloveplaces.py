"""Where the glove's own materials lie in the lower half of its picture (0..1 of that half): the hand laid flat, one large place, eight small ones."""
BODY = (0, 0, .56, 1); A_ = (.57, .66, 1, 1); B = [(.57 + .22 * (i % 2), .495 - .165 * (i // 2), .57 + .22 * (i % 2) + .21, .65 - .165 * (i // 2)) for i in range(8)]
