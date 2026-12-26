"""Runs every scene and checks that the state at the end has the bits written down in `bits.txt`:
for every build given, on one thread and on four.

    python bits.py SCENES_DIR BLOOD_EXE.. [--write]

`--write` makes a new `bits.txt`, which a change of the solver needs. On another system or with a
build for another processor the same list has to hold.
"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

scenes, *exes = [x for x in sys.argv[1:] if x != "--write"]
LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bits.txt")
paths = sorted(p for p in glob.glob(f"{scenes}/*.?d") if not os.path.basename(p).startswith(("rays", "s_ray")))
assert exes and paths


def state(job):
    path, exe, threads = job
    steps = 300 if os.path.basename(path).startswith("s_") else 120
    out = subprocess.run([exe, path, str(steps), "bits", str(threads)], capture_output=True, text=True, check=True).stdout.split()
    return out[out.index("hash") + 1]


jobs = [(p, e, t) for p in paths for e in exes for t in (1, 4)]
with ThreadPoolExecutor(max(1, (os.cpu_count() or 4) // 4)) as pool: got = dict(zip(jobs, pool.map(state, jobs)))
name = lambda p: os.path.basename(p)
if "--write" in sys.argv:
    with open(LIST, "w", newline="\n") as f:
        for p in paths: f.write(f"{name(p)} {got[p, exes[0], 1]}\n")
known = dict(line.split() for line in open(LIST))
assert sorted(known) == sorted(map(name, paths)), "bits.txt lists other scenes"
bad = [f"{name(p)} with {t} threads in {os.path.basename(e)}: {h}, not {known[name(p)]}" for (p, e, t), h in got.items() if h != known[name(p)]]
print("\n".join(bad) or f"ok: {len(paths)} scenes, {len(exes)} builds, 1 and 4 threads, the same bits")
sys.exit(bool(bad))
