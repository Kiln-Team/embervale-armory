"""films.py <out folder> [--only Set,Set] [--kinds turn,run] [--fps 60] [--takes 2] [--check]: every armour set filmed for the mod's pages, in the game Studio runs
(start it with --window 1920x1080 --fps 120; STUDIO_GAME=2 for the second game folder). One film set per zone; sets of a zone one after the other.
  turn   once round the wearer, weapon in hand: MP4, GIF, still     run   a sprint beside the camera, cloak and skirts moving: MP4, GIF
What is there already is left out, so a stopped run goes on where it was."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import argparse, os, sys, time
T = gear_paths.STUDIO; sys.path.insert(0, T); D = os.path.dirname(os.path.abspath(__file__))
import showcase, studio  # noqa: E402
PLACE = {1: "village", 2: "meadow", 3: "desert", 4: "desert", 5: "snow", 6: "meadow", 7: "village"}; LANE = {3: "sandfield", 4: "sandfield", 5: "snowfield"}
SLOT = ("ArmourHead", "ArmourUpperBody", "ArmourArms", "ArmourLowerBody", "ArmourFeet")


def sets():
    for line in open(os.path.join(D, "..", "dresser", "portraits.txt"), encoding="utf-8"):
        if line.strip():
            zone, s, parts, cloak, weapon = line.split()
            n = "Armor_Flameguard_" if s == "Flameguard" else "Armor_Set_" + s
            yield int(zone), s, ["%s=%s%s" % (a, n, b) for a, b in zip(SLOT, parts.split(","))] + ["Ring0=%s%s" % (n, cloak)], weapon


def shot(kind, zone, s, wear):
    if kind == "turn":
        return {"name": s + "_turn", "place": PLACE[zone], "hour": 10, "subject": "player", "wear": wear, "seconds": 8, "gif": 480, "still": 0.06, "settle": 3,
                "camera": {"turn": [20, 380], "pitch": [6, 6], "dist": [3.3, 3.3], "height": [0.95, 0.95], "fov": 40}}
    return {"name": s + "_run", "place": LANE.get(zone, "field"), "hour": 10, "subject": "player", "wear": wear, "seconds": 4, "gif": 480, "still": 0.5, "settle": 2, "follow": True,
            "start": [0, -60], "camera": {"turn": [125, 125], "pitch": [6, 6], "dist": [3.8, 3.8], "height": [0.95, 0.95], "fov": 45}}


calm = showcase.calm


def off(name, *a):
    """the run begins once everything is loaded, just before the first picture"""
    calm(name, *a)
    if name.endswith("_run"):
        studio.say("input Sprint 0 1", True); time.sleep(1.2)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("out"); p.add_argument("--only"); p.add_argument("--kinds", default="turn,run"); p.add_argument("--fps", type=int, default=60); p.add_argument("--size", default="1920x1080"); p.add_argument("--takes", type=int, default=2); p.add_argument("--check", action="store_true")
    a = p.parse_args(); os.makedirs(a.out, exist_ok=True); showcase.calm = off; todo = []
    for kind in a.kinds.split(","):
        for zone, s, wear, weapon in sets():
            if a.only and s not in a.only.split(","): continue
            q = shot(kind, zone, s, wear)
            if not os.path.exists(os.path.join(a.out, q["name"] + ".mp4")): todo.append((q, weapon))
    todo.sort(key=lambda x: x[0]["place"])                # a film set takes a while to build: all of its shots together
    d = {"size": a.size, "fps": a.fps, "gif_fps": 25, "places": {v: v for v in [*PLACE.values(), *LANE.values(), "field"]}, "shots": [q for q, _ in todo]}
    print("%d films" % len(todo), showcase.problems(d) or "list ok")
    if a.check: return
    for q, weapon in todo:
        t = time.time()
        try:
            if weapon == "-": studio.say("hold none 3", True)
            else: studio.bridge("console", text="/hold Weapon_%s 3 4" % (("Flameguard_" if weapon == "MorningStar" else "Set_") + weapon))
            def take():
                try: return showcase.shoot(d, q, a.out)
                finally: studio.say("input off", True)
            print("%s: %.0f %% repeated, %.0f s" % (q["name"], 100 * showcase.best(take, a.takes), time.time() - t), flush=True)
        except (SystemExit, Exception) as e: print(q["name"], "FAILED", repr(e)[:300], flush=True)
    studio.say("clear", True)


if __name__ == "__main__":
    main()
