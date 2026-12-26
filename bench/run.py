"""Times the big scenes in both engines, taking turns, and prints the tables of BENCHMARKS.md.

    python run.py SCENES_DIR BLOOD_EXE BOX2D_EXE BOX3D_EXE [ROUNDS]

Each program runs alone on one thread. On Windows it is kept on the logical processors 0 to 15,
which are the fast cores of an i7-14700KF; on Linux use taskset around this script.
"""
import os, statistics, subprocess, sys
from scenes import BIG, BIG3

where, ours, box2d, box3d = sys.argv[1:5]
rounds = int(sys.argv[5]) if len(sys.argv) > 5 else 5


def run(exe, path, steps):
    p = subprocess.Popen([exe, path, str(steps), "time"], stdout=subprocess.PIPE, text=True, creationflags=0x80 if os.name == "nt" else 0)
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetProcessAffinityMask(int(p._handle), 0xFFFF)
    words = p.communicate()[0].split()
    assert p.returncode == 0
    return dict(zip(words[::2], map(float, words[1::2])))


def span(x):
    return f"{statistics.median(x):,.3g} ({min(x):,.3g} to {max(x):,.3g})" if statistics.median(x) < 100 else f"{statistics.median(x):,.0f} ({min(x):,.0f} to {max(x):,.0f})"


for kind, scenes, box, name in (("2d", BIG, box2d, "Box2D"), ("3d", BIG3, box3d, "Box3D")):
    got = {}
    for r in range(rounds):
        for scene, (_, steps) in scenes.items():
            pair = [("a", ours), ("b", box)]
            for key, exe in pair if r % 2 == 0 else pair[::-1]:
                got.setdefault((scene, key), []).append(run(exe, f"{where}/{scene}.{kind}", steps))
    print(f"\n| {kind} scene | physics{kind[0]}, µs per step | {name}, µs per step | ratio | p99 | {name} p99 |\n|---|---|---|---|---|---|")
    for scene in scenes:
        a, b = got[scene, "a"], got[scene, "b"]
        key = "ray_ns" if scene == "rays" else "mean"
        ratio = [x[key] / y[key] for x, y in zip(a, b)]
        rest = f"{statistics.median(x['p99'] for x in a):,.0f} | {statistics.median(x['p99'] for x in b):,.0f}" if scene != "rays" else " | "
        print(f"| {scene}{' (ns per ray)' if scene == 'rays' else ''} | {span([x[key] for x in a])} | {span([x[key] for x in b])} | {statistics.median(ratio):.2f} | {rest} |")
    print(f"\n| {kind} scene | bodies | awake | touching | {name} touching | boxes close | {name} boxes close | MB | {name} MB | allocations |\n|---|---|---|---|---|---|---|---|---|---|")
    for scene in scenes:
        a, b = got[scene, "a"][0], got[scene, "b"][0]
        hits = f" ({a['hits']:.0f} and {b['hits']:.0f} rays hit)" if scene == "rays" else ""
        print(f"| {scene}{hits} | {a['bodies']:.0f} | {a['awake']:.0f} and {b['awake']:.0f} | {a['touching']:.0f} | {b['touching']:.0f} | {a['contacts']:.0f} | {b['contacts']:.0f} | {a['bytes'] / 1e6:.1f} | {b['bytes'] / 1e6:.1f} | {a['allocs']:.0f} |")
    if "sleep" in scenes: print(f"\nsleep, median step: {got['sleep', 'a'][0]['p50']} µs and {got['sleep', 'b'][0]['p50']} µs")
