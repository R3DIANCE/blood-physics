"""Runs the small scenes in both engines and compares every body at every step.

    python compare.py SCENES_DIR BLOOD_EXE REFERENCE_EXE [2d|3d]

For each scene it prints when the two first differ by more than 1 cm and the largest difference
within the first second and at the end.
"""
import glob, os, struct, subprocess, sys

scenes, ours, theirs = sys.argv[1:4]
kind = sys.argv[4] if len(sys.argv) > 4 else "2d"
STEPS = 300
places = 2 if kind == "2d" else 3


def run(exe, path):
    steps, bodies, rays = [], [], []
    text = subprocess.run([exe, path, str(1 if "ray_field" in path else STEPS), "dump", "1"], capture_output=True, text=True, check=True).stdout
    for line in text.splitlines():
        f = line.split()
        if f[0] == "s": bodies = []; steps.append(bodies)
        elif f[0] == "r": rays.append([float(x) for x in f[1:]])
        else: bodies.append([float(x) for x in f])
    return steps, rays


bad = 0
print(f"{'scene':16} {'bodies':>6} {'>1 cm at step':>14} {'max in 60':>10} {'max at end':>10}")
for path in sorted(glob.glob(f"{scenes}/s_*.{kind}")):
    name = os.path.basename(path)[2:-3]
    (a, ra), (b, rb) = run(ours, path), run(theirs, path)
    assert len(a) == len(b)
    if ra:
        # Rays that start inside a shape are a hit at 0 here and skip that shape there. Box2D hits
        # rounded shapes up to 5 mm deep, so a ray that only grazes one hits it later or not at all.
        words = struct.unpack(f"<{os.path.getsize(path) // 4}f", open(path, "rb").read())
        n = 2 * places
        ways = [words[len(words) - (n + 1) * (len(ra) - i) + 1:][:n] for i in range(len(ra))]
        ways = [[(w[places + k] - w[k]) / 60 for k in range(places)] for w in ways]
        apart = [abs(sum(p * q for p, q in zip(x[1:], w))) for x, y, w in zip(ra, rb, ways)
                 if x[0] != 0 and ((x[0] < 0) != (y[0] < 0) or abs(x[0] - y[0]) * 60 > .02)]
        wrong = sum(1 for c in apart if c > .4)
        print(f"{name:16} {sum(1 for x in ra if x[0] != 0)} rays that start outside, {len(apart)} end more than 2 cm apart, {len(apart) - wrong} of them graze")
        bad += wrong > 0
        continue
    far = [max(sum((p - q) ** 2 for p, q in zip(x[:places], y[:places])) ** .5 for x, y in zip(s, t)) for s, t in zip(a, b)]
    first = next((i for i, d in enumerate(far) if d > .01), None)
    print(f"{name:16} {len(a[0]):6} {str(first):>14} {max(far[:61]):10.5f} {far[-1]:10.5f}")
    # A crash at 250 m/s depends on which corner is solved first, and many solids in one heap soon
    # do too. So does a body that falls on many triangles, since the engines take other points of it.
    # There only the height at the end counts, as the mean over all bodies.
    if name in ("settle", "hills", "mesh_box", "mesh_hull", "heights_box", "heights_hull"):
        height = [sum(b[1] for b in s[-1]) / len(s[-1]) for s in (a, b)]
        print(f"{'':16} mean height {height[0]:.4f} and {height[1]:.4f}")
        bad += abs(height[0] - height[1]) > (.1 if name == "hills" else .03)
    elif name != "fast": bad += max(far[:61]) > .01
print("ok" if not bad else f"{bad} scenes differ")
sys.exit(bad > 0)
