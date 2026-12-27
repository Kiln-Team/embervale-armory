"""Several Meshy helms at a time: python meshy_batch.py preview|refine <set ...>   (prompts in meshy_prompts.json; ids and files in ../<set>_m/)
preview: shape only, 20 credits each. refine: its texture, 10 each. Stops before the balance falls under FLOOR."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import concurrent.futures as cf, glob, json, os, re, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOOL = (gear_paths.EMF + "/meshy.py"); FLOOR = 7449
what, sets = sys.argv[1], sys.argv[2:]; PR = json.load(open(os.path.join(HERE, "meshy_prompts.json"), encoding="utf-8")); cost = {"preview": 20, "refine": 10}[what]
def run(*a, cwd=HERE): r = subprocess.run([sys.executable, "-I", TOOL, *a], capture_output=True, text=True, cwd=cwd); return r.stdout + r.stderr
bal = json.loads(run("balance"))["balance"]; assert bal - cost * len(sets) >= FLOOR, "below FLOOR: %d left" % bal
def one(s):
    d = os.path.join(HERE, "..", s + "_m"); os.makedirs(d, exist_ok=True); f = os.path.join(d, "meshy.json"); J = json.load(open(f)) if os.path.exists(f) else {}
    out = run("preview", PR[s]["shape"], "--polycount", "20000", cwd=d) if what == "preview" else run("refine", J["preview"], PR[s]["paint"], cwd=d)
    m = re.findall(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f-]{22}", out)
    if not m: return s, "no task: " + out[-300:]
    J[what] = m[-1]; json.dump(J, open(f, "w"), indent=1)
    for _ in range(80):
        t = run("status", m[-1], cwd=d)
        if re.search("SUCCEEDED|FAILED|CANCELED", t): break
        time.sleep(8)
    if "SUCCEEDED" not in t: return s, t[-300:]
    run("download", m[-1], os.path.join(d, "meshy_" + what), cwd=d); return s, "ok " + m[-1]
with cf.ThreadPoolExecutor(6) as ex: [print(*r) for r in ex.map(one, sets)]
print("balance", bal, "->", json.loads(run("balance"))["balance"])
