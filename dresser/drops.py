"""drops.py <count> <creature>...     (Studio's venv python; STUDIO_GAME=2 for the second folder)
For each creature: spawn <count>, hold them still, slay them, and sum up what the bags near hold. The player is unkillable meanwhile."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import os, re, sys, time
sys.path.insert(0, gear_paths.STUDIO)
import studio
G = gear_paths.GAME2 if os.environ.get("STUDIO_GAME") == "2" else gear_paths.GAME
LOG = G + "/kiln/logs/kiln.log"


def con(t, quiet=True):
    r = str(studio.bridge("console", text=t))
    if not quiet or "error" in r.lower(): print("  ", t, "->", r[:260], flush=True)
    return r


def loot(r=14):
    at = os.path.getsize(LOG); con("/loot %d" % r); time.sleep(.8)
    with open(LOG, "rb") as f: f.seek(at); t = f.read().decode("utf-8", "replace")
    m = re.findall(r"dresser: loot of (\d+): (.*)", t); return m[-1] if m else ("?", "")


if __name__ == "__main__":
    n = int(sys.argv[1]); con("/up")
    for e in sys.argv[2:]:
        before = loot()
        for i in range(n): con("/creature spawn %s 1 ~%d ~ ~%d" % (e, i % 5 - 2, 3 + i // 5))
        time.sleep(1.5); con("/foes 14 still"); r = con("/slay 14"); time.sleep(6); bags, what = loot()
        print("== %s: %s\n   before %s bags; now %s: %s" % (e, re.findall(r"slain \d+", r), before[0], bags, what[:900]), flush=True)
