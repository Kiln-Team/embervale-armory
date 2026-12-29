"""for view.py (SUN=1): its linear picture in the colours the game's noon gives. Measured, not guessed: sunlit places of the same platform and hour in runs 121, 130 and 133
against the textures there: our old plates (albedo .178 .120 .061 -> .279 .175 .093), the Eclipse's pale belt (.440 .392 .296 -> .546 .434 .275), the Lady's face (.434 .406 .395 -> .596 .475 .364). One power per channel through them."""
import numpy as np
A = np.log([[.178, .120, .061], [.440, .392, .296], [.434, .406, .395]]); G = np.log([[.279, .175, .093], [.546, .434, .275], [.596, .475, .364]]); K = np.array([np.polyfit(A[:, c], G[:, c], 1) for c in range(3)])
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
game = lambda a: srgb(np.clip(np.exp(K[:, 1] + K[:, 0] * np.log(np.maximum(a, 1e-5))), 0, 1))
