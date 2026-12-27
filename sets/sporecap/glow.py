# run by ../two_sets/fit_head.py: the brown cap becomes pale grey-green, its warts and the small mushrooms glow teal
Q = np.where(np.isnan(P), -9, inv(P)); c = base[..., :3]
cap = np.clip((Q[..., 2] - .14) / .04, 0, 1); lum = c.mean(-1); warm = np.clip((c[..., 0] - c[..., 2] - .06) / .10, 0, 1)
rim = np.clip((np.hypot(Q[..., 0], Q[..., 1]) - .45) / .4, 0, 1)
tone = np.array([.66, .84, .76]) * (1 - rim[..., None]) + np.array([.86, .82, .66]) * rim[..., None]
new_c = np.clip((lum * 1.45)[..., None], 0, 1) * tone
k = (cap * warm)[..., None]; base[..., :3] = c * (1 - k) + new_c * k
wart = cap * (1 - warm) * np.clip((lum - .45) / .15, 0, 1)
emis += (wart * 1.0)[..., None] * np.array([.10, .80, .95]); print("HEAD glowing texels", int((wart > .5).sum()))
