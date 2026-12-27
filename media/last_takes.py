"""last_takes.py <folder> [vista,end]: the wide view of the peak (Stormcrown, 7 s) and the pull-back behind the end card (Flameguard, 11 s), from outside; run /clean on first"""
import os, sys
import ring, films, showcase, studio
out, only = sys.argv[1], (sys.argv[2:] or ["vista,end"])[0].split(","); os.makedirs(out, exist_ok=True); S = {s: (w, h) for _, s, w, h in films.sets()}
SHOTS = {"vista": ("Stormcrown", "howling_peak", 18.5, 7, {"turn": [70, 15], "pitch": [9, 2], "dist": [15, 4.4], "height": [1.4, 1.1], "fov": 34}),
         "end": ("Flameguard", "woodgard", 9.5, 11, {"turn": [30, -40], "pitch": [-4, 6], "dist": [3.8, 9.5], "height": [1.0, 1.5], "fov": 30})}
for n in only:
    s, place, hour, sec, cam = SHOTS[n]; wear, weapon = S[s]; ring.hold(weapon)
    d = {"outside": True, "size": "1920x1080", "fps": 60, "places": {place: ring.where(place)}, "shots": []}
    q = {"name": n, "place": place, "hour": hour, "subject": "player", "wear": wear, "seconds": sec, "settle": 3, "camera": cam}
    print(n, "%.0f %% repeated" % (100 * showcase.best(lambda: showcase.shoot(d, q, out), 2)), flush=True)
