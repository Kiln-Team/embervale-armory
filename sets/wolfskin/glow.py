# run by ../two_sets/fit_head.py: ember light in the wolf's two eyes (their yellow irises, by place and colour)
Q = np.where(np.isnan(P), 9, inv(P)); c = base[..., :3]
yellow = (c[..., 0] > .35) & (c[..., 2] < .62 * c[..., 0])
on = np.zeros((N, N), bool)
for s in (1, -1): on |= yellow & (np.abs(Q[..., 0] - s * .103) < .045) & (np.abs(Q[..., 2] - .728) < .026) & (Q[..., 1] < 0)
emis[on] = (4.0, 1.15, .10); print("HEAD eye texels", int(on.sum()))
