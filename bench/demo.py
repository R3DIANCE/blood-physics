"""Draws the two pictures of the README from what the packages computed.

    python demo.py BLOOD_EXE OUT_DIR        needs Pillow and NumPy
"""
import itertools, math, os, random, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw
from scenes import DISTANCE, DYNAMIC, HINGE, BALL, KINEMATIC, STATIC, Flat, Solid, turned, some_turn

exe, out = sys.argv[1:3]
INK, PAPER, GREY = (38, 42, 51), (250, 249, 246), (203, 205, 208)
COLORS = [(214, 74, 58), (239, 159, 53), (64, 145, 108), (52, 116, 173), (122, 90, 158)]


def simulate(scene, steps, kind):
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "demo." + kind)
        scene.save(path)
        text = subprocess.run([exe, path, str(steps), "dump", "3"], capture_output=True, text=True, check=True).stdout
    frames = []
    for line in text.splitlines():
        f = line.split()
        if f[0] == "s": frames.append([])
        elif f[0] != "r": frames[-1].append([float(x) for x in f])
    return frames


def save(name, frames):
    # One palette for all frames, or colours flicker.
    base = frames[len(frames) // 2].quantize(48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    frames = [f.quantize(palette=base, dither=Image.Dither.NONE) for f in frames]
    path = os.path.join(out, name)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=50, loop=0, optimize=True)
    print(path, os.path.getsize(path) // 1024, "KB,", len(frames), "frames")


def flat():
    s, r, parts = Flat(sleep=True), random.Random(4), []
    line = lambda a, b: (s.segment(a, b), parts.append((s.n - 1, "line", [a, b], 0)))
    poly = lambda p, rad=0: parts.append((s.n - 1, "poly", p, rad))
    box = lambda x, y: [(-x, -y), (x, -y), (x, y), (-x, y)]
    g = s.body(STATIC, 0, 0)
    for a, b in (((-12, 0), (12, 0)), ((-12, 0), (-12, 14)), ((12, 0), (12, 14)), ((-12, 8.5), (-7, 7)), ((12, 6), (7, 4.6))): line(a, b)
    # A bridge of hinged planks.
    last = g
    for i in range(10):
        b = s.body(DYNAMIC, -6.5 + i, 7); s.box(.5, .1, d=3); poly(box(.5, .1))
        s.joint(HINGE, last, b, (-7, 7) if i == 0 else (.5, 0), (-.5, 0)); last = b
    s.joint(HINGE, last, g, (.5, 0), (3.02, 7))
    # A driven wheel.
    w = s.body(DYNAMIC, 7, 1.9)
    for a in (0, math.pi / 3, 2 * math.pi / 3):
        s.box(1.7, .12, (0, 0), a, d=5); parts.append((w, "poly", [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in box(1.7, .12)], 0))
    s.joint(HINGE, g, w, (7, 1.9), motor=(1.6, 4000))
    # A pyramid in the way.
    for i in range(6):
        for j in range(6 - i): s.body(DYNAMIC, -8 + j * .82 + i * .41, .4 + i * .8); s.box(.4, .4); poly(box(.4, .4))
    for i in range(110):
        s.body(DYNAMIC, r.uniform(-6, 2) if i % 3 else r.uniform(-11, -8), 11 + i * .55, r.uniform(-3, 3)); k = i % 4
        if k == 0: q = r.uniform(.25, .45); s.circle(q); parts.append((s.n - 1, "circle", [(0, 0)], q))
        elif k == 1: h = r.uniform(.25, .5); s.capsule((-h, 0), (h, 0), .2); parts.append((s.n - 1, "line", [(-h, 0), (h, 0)], .2))
        elif k == 2: a, b = r.uniform(.25, .5), r.uniform(.25, .5); s.box(a, b); poly(box(a, b))
        else: n = r.randint(3, 7); p = [(.45 * math.cos(math.tau * i / n), .45 * math.sin(math.tau * i / n)) for i in range(n)]; s.poly(p); poly(p)
    K, W, H = 60, 1440, 840
    images = []
    for state in simulate(s, 540, "2d"):
        im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
        for b, kind, pts, rad in parts:
            x, y, c, n = state[b][:4]
            to = lambda p: (W / 2 + K * (x + c * p[0] - n * p[1]), H - 20 - K * (y + n * p[0] + c * p[1]))
            q, color = [to(p) for p in pts], GREY if b == g else COLORS[b % 5]
            if kind == "poly": d.polygon(q, fill=color); d.line(q + q[:2], fill=INK, width=4, joint="curve")
            elif b == g: d.line(q, fill=INK, width=7)
            else:
                for t, col in ((rad * K, INK), (rad * K - 4, color)):
                    if len(q) == 2: d.line(q, fill=col, width=round(2 * t))
                    for u, v in q: d.ellipse((u - t, v - t, u + t, v + t), fill=col)
                if kind == "circle": u, v = to((rad, 0)); d.line([q[0], (u, v)], fill=INK, width=4)
        images.append(im.resize((540, 315), Image.Resampling.LANCZOS))
    save("2d.gif", images)


def faces(points):
    """The faces of a convex hull, as rings of points."""
    p, seen, rings = np.array(points, float), set(), []
    for i, j, k in itertools.combinations(range(len(p)), 3):
        n = np.cross(p[j] - p[i], p[k] - p[i])
        if np.linalg.norm(n) < 1e-9: continue
        n /= np.linalg.norm(n); h = (p - p[i]) @ n
        if h.max() > 1e-6: n, h = -n, -h
        if h.max() > 1e-6: continue
        on = tuple(np.nonzero(h > -1e-6)[0])
        if on in seen: continue
        seen.add(on); c = p[list(on)].mean(0); u = p[on[0]] - c; v = np.cross(n, u)
        rings.append((sorted(on, key=lambda t: math.atan2((p[t] - c) @ v, (p[t] - c) @ u)), n))
    return p, rings


def solid():
    s, r, parts = Solid(sleep=True), random.Random(7), []
    box = lambda x, y, z: [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    add = lambda kind, pts, rad=0, color=None: parts.append((s.n - 1, kind, faces(pts) if kind == "hull" else np.array(pts, float), rad, color))
    s.body(STATIC, (0, -.5, 0)); s.box(9, .5, 6); add("hull", box(9, .5, 6), 0, GREY)
    for i in range(4): s.body(STATIC, (-7.5 + i * 1.6, 3.2 - i * .8, 0)); s.box(.8, .4, 3); add("hull", box(.8, .4, 3), 0, GREY)
    # A wrecking ball on a chain of ball joints, and a wall for it.
    last = s.body(STATIC, (6, 9, 0)); s.box(.3, .3, .3, cat=2, mask=0); add("hull", box(.3, .3, .3), 0, GREY)
    for i in range(6):
        b = s.body(DYNAMIC, (6.5 + i, 9, 0)); s.capsule((-.4, 0, 0), (.4, 0, 0), .1, d=20, cat=2, mask=0); add("line", [(-.4, 0, 0), (.4, 0, 0)], .1, INK)
        s.joint(BALL, last, b, (0, 0, 0) if i == 0 else (.5, 0, 0), (-.5, 0, 0)); last = b
    b = s.body(DYNAMIC, (13.3, 9, 0)); s.sphere(.9, d=8); add("circle", [(0, 0, 0)], .9, (84, 88, 98)); s.joint(BALL, last, b, (.5, 0, 0), (-.8, 0, 0))
    for y in range(5):
        for z in range(6): s.body(DYNAMIC, (2.6, .4 + y * .8, -2.4 + z * .9 + (y % 2) * .45)); s.box(.4, .4, .43); add("hull", box(.4, .4, .43))
    for i in range(70):
        s.body(DYNAMIC, (r.uniform(-7.5, -5), 6 + i * .5, r.uniform(-2, 2)), some_turn(r)); k = i % 4
        if k == 0: q = r.uniform(.25, .45); s.sphere(q); add("circle", [(0, 0, 0)], q)
        elif k == 1: h = r.uniform(.25, .45); s.capsule((-h, 0, 0), (h, 0, 0), .22); add("line", [(-h, 0, 0), (h, 0, 0)], .22)
        elif k == 2: a = [r.uniform(.25, .45) for _ in range(3)]; s.box(*a); add("hull", box(*a))
        else:
            p = []
            while len(p) < 9:
                v = [r.gauss(0, 1) for _ in range(3)]; n = math.sqrt(sum(x * x for x in v)); p.append([.5 * x / n for x in v])
            s.hull(p); add("hull", p)
    W, H, eye, look = 1440, 840, np.array([1.5, 9.5, 19.0]), np.array([.2, 2.6, 0])
    f = look - eye; f /= np.linalg.norm(f); right = np.cross(f, (0, 1, 0)); right /= np.linalg.norm(right); up = np.cross(right, f)
    sun = np.array([.45, .8, .4]); sun /= np.linalg.norm(sun)
    def project(p): q = p - eye; z = q @ f; return W / 2 + 1500 * (q @ right) / z, H / 2 - 1500 * (q @ up) / z, z
    shade = lambda color, k: tuple(round(x * k) for x in color)
    images = []
    for state in simulate(s, 480, "3d"):
        jobs = []
        for b, kind, shape, rad, color in parts:
            p, (x, y, z, w) = np.array(state[b][:3]), state[b][3:7]
            m = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
            color = color or COLORS[b % 5]
            depth = project(p)[2] + (100 if b == 0 else 0)
            if kind == "hull":
                q = shape[0] @ m.T + p; flat_ = [project(v)[:2] for v in q]
                for ring, n in shape[1]:
                    n = m @ n
                    if (q[ring[0]] - eye) @ n < 0: jobs.append((depth, "hull", [flat_[i] for i in ring], shade(color, .62 + .38 * max(0, n @ sun)), 0))
            else: jobs.append((depth, kind, [project(v) for v in shape @ m.T + p], color, rad))
        im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
        for _, kind, q, color, rad in sorted(jobs, key=lambda j: -j[0]):
            if kind == "hull": d.polygon(q, fill=color); d.line(q + q[:2], fill=shade(color, .72), width=2)
            else:
                for off, size, k in ((0, 1, .72), (.12, .84, .9), (.28, .5, 1)):
                    g = [(u + off * rad * 1500 / z, v - off * rad * 1500 / z, size * rad * 1500 / z) for u, v, z in q]
                    if len(g) == 2: d.line([g[0][:2], g[1][:2]], fill=shade(color, k), width=round(2 * g[0][2]))
                    for u, v, t in g: d.ellipse((u - t, v - t, u + t, v + t), fill=shade(color, k))
        images.append(im.resize((540, 315), Image.Resampling.LANCZOS))
    save("3d.gif", images)


os.makedirs(out, exist_ok=True)
flat()
solid()
