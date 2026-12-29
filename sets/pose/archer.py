"""The bow in the left hand, at rest and drawn, without Blender: hold(M, bow) and draw(M) for armour.py. Bow as built: z along it, the archer at -y, grip at the origin."""
import math
import numpy as np
import figure as f
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
PHI, TW = 11.5, math.radians(20)      # how far the limbs turn at full draw; how the wrist turns the bow about its length, so that the string lies beside the forearm
f.P["draw"] = [(1, [(Z, -26)]), (2, [(Z, 6), (X, -20), (Y, -4)]), (3, [(X, 10)]), (4, [(X, 8)]), (6, [(Z, 0), (X, 20), (Y, 6)]), (7, [(X, 6)]), (8, [(X, -10)]), (13, [(Z, -12)]), (15, [(Z, -24)]), (16, [(Z, 22)]), (17, [(Z, 34), (X, 3)])]
GRIP = np.array((-.246, -.565, 1.395)); col = lambda *v: np.stack(v, 1); fr = lambda d, p: (lambda d, p: (lambda q: col(d, q, np.cross(d, q)))(unit(p - d * d.dot(p))))(unit(d), np.asarray(p, float)); fq = lambda a, b: col(a, b, np.cross(a, b))
D_, N_ = unit((.5, 0, -.86)), unit((-.86, 0, -.5)); C_ = np.array((.575, .070, .937)) + N_ * .030 - D_ * .012; Z_ = np.array((0, -1., 0)); HOLD = col(np.cross(D_, Z_), D_, Z_)
def rot(ax, a): x, y, z = unit(ax); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def flex(phi): a = math.radians(phi); y, z = .59, .262; ny, nz = .1 + y * math.cos(a) - z * math.sin(a), z * math.cos(a) + y * math.sin(a); return nz + math.sqrt(.69 ** 2 - ny ** 2) - .262


def draw(M):
    """both arms set from the places of the wrists: the left stretched, the right hand before the right shoulder -> matrices, where the string is held"""
    M = M.copy(); H, par = f.cs.skeleton(); cant = .05; tgt = np.array((0, -1., 0)); up = np.array((-math.sin(cant), 0, math.cos(cant))); want = col(np.cross(tgt, up), tgt, up); HL = want @ HOLD.T; dR = unit((-.5, 0, -.86)); HR = fq(tgt, up) @ fq(dR, np.array((0, -1., 0))).T; pull = GRIP + want @ (0, -(.262 + flex(PHI)), 0); at = lambda j: M[j][:3, :3] @ H[j] + M[j][:3, 3]
    def turn(j, W):
        old = M.copy(); new = np.eye(4); new[:3, :3] = W; new[:3, 3] = at(j) - W @ H[j]; G = new @ np.linalg.inv(old[j]); todo = [j]
        while todo: q = todo.pop(); M[q] = G @ old[q]; todo += [c for c in range(len(M)) if par[c] == q and c != q]
    for a, b, c, W, p, c0, pole in ((40, 42, 44, HL, GRIP, C_, (.35, .35, -.8)), (70, 72, 74, HR, pull + (0, -.012, 0), C_ * (-1, 1, 1), (-.55, .75, .10))):
        pole = np.array(pole); s0, e0, w0 = H[a], H[b], H[c]; s = at(a); t = p + W @ (w0 - c0); L1, L2 = np.linalg.norm(e0 - s0), np.linalg.norm(w0 - e0); d = t - s; far = np.linalg.norm(d); D = min(far, (L1 + L2) * .999); d = unit(d); k = (L1 ** 2 - L2 ** 2 + D * D) / (2 * D); q = unit(pole - d * pole.dot(d)); e = s + d * k + q * math.sqrt(max(L1 ** 2 - k * k, 0)); t = s + d * D; p0 = e0 - (s0 + w0) / 2
        A = fr(e - s, q) @ fr(e0 - s0, p0).T; B = fr(t - e, q) @ fr(w0 - e0, p0).T; turn(a, A); turn(b, B); R = W @ B.T; an = math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1)); ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]); turn(c - 1, rot(ax, an / 2) @ B if an > 1e-3 else B); turn(c, W)
        if far > D + .002: print("arm", a, "short by %.0f mm" % (1000 * (far - D)))
    return M, pull


def bent(V, W, phi):
    """the bow's own points with its limbs turned and the string drawn"""
    B = np.repeat(np.eye(4)[None], 102, 0)
    for j, s in ((3, 1), (2, -1)): R = rot(X, math.radians(phi) * s); h = np.array((0, 0, .1 * s)); B[j][:3, :3] = R; B[j][:3, 3] = h - R @ h
    B[5][1, 3] = -flex(phi) if phi else 0; return f.bend(V, W, B)


def hold(M, V, W, drawn=False):
    R = HOLD if drawn else HOLD @ rot(Z, TW); Q = (bent(V, W, PHI) if drawn else V) @ R.T + C_; return Q @ M[44][:3, :3].T + M[44][:3, 3]


def arrow(pull):
    """a plain shaft with a head, from the string past the hand"""
    a = np.arange(6) * math.pi / 3; ring = lambda y, r: np.stack([np.cos(a) * r, np.full(6, y), np.sin(a) * r], 1); R = [ring(0, .0035), ring(-.80, .0035), ring(-.80, .0090), ring(-.86, .0002)]; V = np.concatenate(R) + pull; T = [t for k in range(3) for i in range(6) for t in ((k * 6 + i, k * 6 + (i + 1) % 6, k * 6 + 6 + i), (k * 6 + (i + 1) % 6, k * 6 + 6 + (i + 1) % 6, k * 6 + 6 + i))]; return V, np.array(T)
