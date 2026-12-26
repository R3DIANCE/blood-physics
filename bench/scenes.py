"""Writes the scenes that both the Blood packages and Box2D/Box3D run, as plain f32 numbers.

    python scenes.py OUT_DIR
"""
import math, random, struct, sys, os

INF = 65535.0


class Flat:
    """A 2D scene."""

    def __init__(s, gravity=(0, -10), substeps=4, sleep=False):
        s.w = [*gravity, substeps, 1 if sleep else 0]
        s.n = 0

    def body(s, kind, x, y, a=0.0, v=(0, 0), w=0.0, bullet=False):
        s.w += [0, kind, x, y, math.cos(a), math.sin(a), *v, w, bullet]
        s.n += 1
        return s.n - 1

    def mat(s, op, m):
        m = {**dict(f=0.6, e=0.0, d=1.0, cat=1, mask=INF), **m}
        s.w += [op, m["f"], m["e"], m["d"], m["cat"], m["mask"]]

    def circle(s, r, c=(0, 0), **m):
        s.mat(1, m); s.w += [*c, r]

    def capsule(s, a, b, r, **m):
        s.mat(2, m); s.w += [*a, *b, r]

    def box(s, hx, hy, c=(0, 0), a=0.0, r=0.0, **m):
        s.mat(3, m); s.w += [hx, hy, *c, math.cos(a), math.sin(a), r]

    def poly(s, pts, r=0.0, **m):
        s.mat(4, m); s.w += [r, len(pts)]
        for p in pts: s.w += p

    def segment(s, a, b, **m):
        s.mat(5, m); s.w += [*a, *b]

    def joint(s, kind, a, b, pa=(0, 0), pb=(0, 0), aa=0.0, ab=0.0, collide=False, length=1.0, limits=None, motor=None, spring=None):
        s.w += [6, kind, a, b, *pa, aa, *pb, ab, collide, length]
        for x, n in ((limits, 2), (motor, 2), (spring, 3)):
            s.w += [1, *x] if x else [0] * (n + 1)

    def ray(s, a, b):
        s.w += [7, *a, *b]

    def save(s, path):
        with open(path, "wb") as f: f.write(struct.pack(f"<{len(s.w)}f", *map(float, s.w)))


def turned(axis, angle):
    n = math.sqrt(sum(x * x for x in axis))
    k = math.sin(angle / 2) / n
    return (axis[0] * k, axis[1] * k, axis[2] * k, math.cos(angle / 2))


STILL = (0, 0, 0, 1)


class Solid:
    """A 3D scene."""

    def __init__(s, gravity=(0, -10, 0), substeps=4, sleep=False):
        s.w = [*gravity, substeps, 1 if sleep else 0]
        s.n = 0

    def body(s, kind, p, q=STILL, v=(0, 0, 0), w=(0, 0, 0), bullet=False):
        s.w += [0, kind, *p, *q, *v, *w, bullet]
        s.n += 1
        return s.n - 1

    mat = Flat.mat
    save = Flat.save

    def sphere(s, r, c=(0, 0, 0), **m):
        s.mat(1, m); s.w += [*c, r]

    def capsule(s, a, b, r, **m):
        s.mat(2, m); s.w += [*a, *b, r]

    def box(s, hx, hy, hz, c=(0, 0, 0), q=STILL, **m):
        s.mat(3, m); s.w += [hx, hy, hz, *c, *q]

    def hull(s, pts, **m):
        s.mat(4, m); s.w += [len(pts)]
        for p in pts: s.w += p

    def mesh(s, pts, tris, **m):
        s.mat(8, m); s.w += [len(pts), len(tris)]
        for p in pts: s.w += p
        for t in tris: s.w += t

    def heights(s, cols, rows, step, h, **m):
        s.mat(9, m); s.w += [cols, rows, step, step, *h]

    def joint(s, kind, a, b, pa=(0, 0, 0), pb=(0, 0, 0), qa=STILL, qb=STILL, collide=False, length=1.0, limits=None, motor=None, spring=None, cone=None, steer=None):
        s.w += [6, kind, a, b, *pa, *qa, *pb, *qb, collide, length]
        for x, n in ((limits, 2), (motor, 2), (spring, 3), (cone, 1)):
            s.w += [1, *x] if x else [0] * (n + 1)
        if kind == WHEEL: s.w += [1, *steer] if steer else [0]

    def ray(s, a, b):
        s.w += [7, *a, *b]


HINGE, DISTANCE, SLIDER, WELD, BALL, WHEEL = range(6)
STATIC, KINEMATIC, DYNAMIC = range(3)


# The next four follow box2d/shared/benchmarks.c.
def large_pyramid(n=100):
    s = Flat()
    s.body(STATIC, 0, -1); s.box(100, 1)
    for i in range(n):
        for j in range(i, n):
            s.body(DYNAMIC, (i + 1) * .5 + (j - i) - .5 * n, i + .5); s.box(.5, .5)
    return s


def asleep():
    """2,000 stacks of five boxes, which come to rest and fall asleep."""
    s = Flat(sleep=True); s.body(STATIC, 0, 0)
    for i in range(20): s.segment((-151, i * 11.0), (151, i * 11.0))
    for i in range(20):
        for j in range(100):
            for k in range(5): s.body(DYNAMIC, j * 3 - 148.5, k + .5 + i * 11.0); s.box(.5, .5)
    return s


def many_pyramids():
    s = Flat(); s.body(STATIC, 0, 0)
    wide = 20 * 11.0
    for i in range(20): s.segment((-.5 * wide, i * 11.0), (.5 * wide, i * 11.0))
    for i in range(20):
        for j in range(20):
            cx = -.5 * wide + j * 11 + 1
            for k in range(10):
                for l in range(k, 10):
                    s.body(DYNAMIC, (k + 1) * .5 + (l - k) + cx - .5, k + .5 + i * 11.0); s.box(.5, .5)
    return s


def joint_grid(n=100):
    s = Flat()
    for k in range(n):
        for i in range(n):
            b = s.body(STATIC if n // 2 - 3 <= k <= n // 2 + 3 and i == 0 else DYNAMIC, k, -i)
            s.circle(.4, cat=2, mask=1)
            if i: s.joint(HINGE, b - 1, b, (0, -.5), (0, .5))
            if k: s.joint(HINGE, b - n, b, (.5, 0), (-.5, 0))
    return s


def tumbler(n=45):
    s = Flat()
    g = s.body(STATIC, 0, 0)
    b = s.body(DYNAMIC, 0, 10)
    for h, c in (((.5, 10), (10, 0)), ((.5, 10), (-10, 0)), ((10, .5), (0, 10)), ((10, .5), (0, -10))): s.box(*h, c, d=50)
    s.joint(HINGE, g, b, (0, 10), (0, 0), motor=(math.radians(25), 1e8))
    for i in range(n):
        for j in range(n):
            s.body(DYNAMIC, -.2 * n + j * .4, -.2 * n + 10 + i * .4); s.box(.125, .125)
    return s


def some_shape(s, r, k, size=.5, **m):
    if k == 0: s.circle(r.uniform(.4, 1) * size, **m)
    elif k == 1: s.capsule((-r.uniform(.2, .8) * size, 0), (r.uniform(.2, .8) * size, 0), r.uniform(.2, .5) * size, **m)
    elif k == 2: s.box(r.uniform(.3, 1) * size, r.uniform(.3, 1) * size, **m)
    elif k == 3:
        n = r.randint(5, 8); t = r.uniform(0, 1)
        s.poly([(size * math.cos(t + math.tau * i / n), size * math.sin(t + math.tau * i / n)) for i in range(n)], **m)
    else: s.box(r.uniform(.3, .9) * size, r.uniform(.3, .9) * size, r=.1 * size, **m)


def mix(n=5000, sleep=False):
    """Shapes of every kind rain into a bin and settle."""
    r = random.Random(1)
    s = Flat(sleep=sleep)
    s.body(STATIC, 0, 0); s.box(51, 1, (0, -1)); s.box(1, 100, (-51, 99)); s.box(1, 100, (51, 99))
    for i in range(n):
        s.body(DYNAMIC, (i % 80) * 1.2 - 47.4 + r.uniform(-.05, .05), 1 + (i // 80) * 1.25, r.uniform(-3, 3)); some_shape(s, r, i % 5)
    return s


def rays(n=10000):
    """Rays through a field of 10,000 static shapes."""
    r = random.Random(2)
    s = Flat()
    for i in range(10000):
        s.body(STATIC, r.uniform(-150, 150), r.uniform(-150, 150), r.uniform(-3, 3)); some_shape(s, r, i % 5)
    for i in range(n):
        a = (r.uniform(-150, 150), r.uniform(-150, 150)); t = r.uniform(0, math.tau)
        s.ray(a, (a[0] + 60 * math.cos(t), a[1] + 60 * math.sin(t)))
    return s


# The next four follow box3d/shared/benchmarks.c.
def large_pyramid3(n=90):
    s = Solid()
    s.body(STATIC, (0, -1, 0)); s.box(400, 1, 400)
    for i in range(n):
        for j in range(i, n):
            s.body(DYNAMIC, ((i + 1) * .5 + (j - i) - .5 * n, i + .5, 0)); s.box(.5, .5, .5, d=100)
    return s


def asleep3():
    """2,025 stacks of five boxes, which come to rest and fall asleep."""
    s = Solid(sleep=True)
    s.body(STATIC, (0, -1, 0)); s.box(80, 1, 80)
    for i in range(45):
        for j in range(45):
            for k in range(5): s.body(DYNAMIC, (i * 3 - 66, k + .5, j * 3 - 66)); s.box(.5, .5, .5)
    return s


def many_pyramids3():
    s = Solid(); g = .5 * 14 * 11
    s.body(STATIC, (0, -1, 0)); s.box(g, 1, g)
    for i in range(14):
        z = -g + 1 + i * 2 * (g - 1) / 13
        for j in range(14):
            cx = -g + j * 11 + 1
            for k in range(10):
                for l in range(k, 10):
                    s.body(DYNAMIC, ((k + 1) * .5 + (l - k) + cx - .5, k + .5, z)); s.box(.5, .5, .5, d=100)
    return s


def joint_grid3(n=100):
    s = Solid()
    for k in range(n):
        for i in range(n):
            b = s.body(STATIC if i == 0 else DYNAMIC, (k, -i, 0))
            s.sphere(.4, cat=2, mask=INF - 2)
            if i: s.joint(BALL, b - 1, b, (0, -.5, 0), (0, .5, 0))
            if k: s.joint(BALL, b - n, b, (.5, 0, 0), (-.5, 0, 0))
    return s


def washer(n=20):
    s = Solid()
    s.body(STATIC, (0, -1, 0)); s.box(60, 1, 60)
    s.body(KINEMATIC, (0, 21, 0), v=(.001, -.002, 0), w=(0, 0, math.radians(25)))
    ring = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z)
    for i in range(36):
        a, b = i * math.pi / 18, (i + 1) * math.pi / 18
        c, d = a - .1 * math.pi / 18, b + .1 * math.pi / 18
        s.hull([ring(r, x, z) for z in (-10, 10) for x in (c, d) for r in (16, 18)])
        if i % 9 == 0: s.hull([ring(r, x, z) for z in (-10, 10) for x in (a, b) for r in (14, 16)])
    for i in range(n):
        for j in range(n):
            for k in range(n):
                s.body(DYNAMIC, (-.4 * n + i * .8, -.4 * n + 21 + j * .8, -.4 * n + k * .8)); s.box(.2, .2, .2)
    return s


def ball_points(r, n, size):
    """Corners spread over a ball."""
    t = r.uniform(0, 6)
    out = []
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; h = math.sqrt(1 - y * y); a = t + i * 2.399963
        out.append((size * h * math.cos(a), size * y, size * h * math.sin(a)))
    return out


def some_solid(s, r, k, size=.5, **m):
    if k == 0: s.sphere(r.uniform(.4, 1) * size, **m)
    elif k == 1: s.capsule((-r.uniform(.2, .8) * size, 0, 0), (r.uniform(.2, .8) * size, 0, 0), r.uniform(.2, .5) * size, **m)
    elif k == 2: s.box(r.uniform(.3, 1) * size, r.uniform(.3, 1) * size, r.uniform(.3, 1) * size, **m)
    else: s.hull(ball_points(r, r.choice((6, 8, 12, 16)), r.uniform(.6, 1) * size), **m)


def some_turn(r):
    return turned((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)), r.uniform(-3, 3))


def mix3(n=5000, wide=16, sleep=False):
    """Shapes of every kind rain into a bin and settle."""
    r = random.Random(1)
    s = Solid(sleep=sleep); h = wide * .6 + .1
    s.body(STATIC, (0, 0, 0)); s.box(h + 2, 1, h + 2, (0, -1, 0))
    for c, x, z in (((h + 1, 50, 0), 1, h + 2), ((-h - 1, 50, 0), 1, h + 2), ((0, 50, h + 1), h, 1), ((0, 50, -h - 1), h, 1)): s.box(x, 50, z, c)
    for i in range(n):
        l, p = divmod(i, wide * wide); z, x = divmod(p, wide)
        s.body(DYNAMIC, ((x + .5) * 1.2 - wide * .6 + r.uniform(-.05, .05), 1 + l * 1.25, (z + .5) * 1.2 - wide * .6), some_turn(r)); some_solid(s, r, i % 4)
    return s


def rays3(n=10000, m=10000, half=40):
    """Rays through a field of static shapes."""
    r = random.Random(2)
    s = Solid(); spot = lambda: tuple(r.uniform(-half, half) for _ in range(3))
    for i in range(m):
        s.body(STATIC, spot(), some_turn(r)); some_solid(s, r, i % 4)
    for i in range(n):
        a = spot(); d = [r.gauss(0, 1) for _ in range(3)]; k = 60 / math.sqrt(sum(x * x for x in d))
        s.ray(a, [p + k * x for p, x in zip(a, d)])
    return s


def grid(cols, rows, step, h):
    """The triangles of a grid of heights, cut as both engines cut height fields."""
    at = lambda c, r: r * cols + c
    pts = [(c * step, h[at(c, r)], r * step) for r in range(rows) for c in range(cols)]
    return pts, [t for r in range(rows - 1) for c in range(cols - 1)
                 for t in ((at(c, r), at(c, r + 1), at(c + 1, r)), (at(c + 1, r + 1), at(c + 1, r), at(c, r + 1)))]


def hills(cols, rows, step, high):
    return [high * (math.sin(c * step * .5) * math.cos(r * step * .4) + .3 * math.sin(c * step * 1.7 + r * step * 1.3)) for r in range(rows) for c in range(cols)]


def terrain(n=5000, as_mesh=False):
    """The shapes of `mix` fall on hills of 80,000 triangles and roll into the valleys."""
    r = random.Random(1)
    s = Solid(); wide = 64; size = 201; step = .5
    s.body(STATIC, (-50, 0, -50)); h = hills(size, size, step, 1.5)
    if as_mesh: s.mesh(*grid(size, size, step, h))
    else: s.heights(size, size, step, h)
    for i in range(n):
        l, p = divmod(i, wide * wide); z, x = divmod(p, wide)
        s.body(DYNAMIC, ((x + .5) * 1.2 - wide * .6 + r.uniform(-.05, .05), 3 + l * 1.25, (z + .5) * 1.2 - wide * .6), some_turn(r)); some_solid(s, r, i % 4)
    return s


# Small scenes in which the exact motion is compared.
def small():
    yield "fall", (s := Flat()); s.body(DYNAMIC, 0, 100, v=(3, 0), w=1); s.box(.5, .3, (.2, .1))
    yield "drop", (s := Flat()); s.body(STATIC, 0, -1); s.box(20, 1); s.body(DYNAMIC, 0, 2, .3); s.box(.5, .5)
    yield "circle_drop", (s := Flat()); s.body(STATIC, 0, 0); s.segment((-20, 0), (20, 0)); s.body(DYNAMIC, 0, 2, v=(2, 0)); s.circle(.5)
    yield "capsule_drop", (s := Flat()); s.body(STATIC, 0, -1); s.box(20, 1); s.body(DYNAMIC, 0, 2, .4); s.capsule((-.5, 0), (.5, 0), .25)
    yield "capsules", (s := Flat())
    s.body(STATIC, 0, 0); s.capsule((-5, 0), (5, 0), .5); s.body(DYNAMIC, .2, 2, .4); s.capsule((-.5, 0), (.5, 0), .25)
    yield "round_box", (s := Flat()); s.body(STATIC, 0, -1); s.box(20, 1); s.body(DYNAMIC, 0, 2, .3); s.box(.4, .3, r=.1)
    yield "poly_on_poly", (s := Flat())
    s.body(STATIC, 0, 0); s.poly([(-5, 0), (5, 0), (4, 1), (-4, 1)]); s.body(DYNAMIC, .3, 3, .5); s.poly([(-.5, -.4), (.5, -.4), (.6, .2), (0, .6)])
    yield "slide", (s := Flat()); s.body(STATIC, 0, 0, .5); s.box(50, 1); s.body(DYNAMIC, 0, 1.75, .5); s.box(.5, .5, f=.3)
    yield "bounce", (s := Flat()); s.body(STATIC, 0, -1); s.box(20, 1); s.body(DYNAMIC, 0, 4, v=(1, 0)); s.circle(.5, e=.7)
    yield "stack", (s := Flat()); s.body(STATIC, 0, -1); s.box(20, 1)
    for i in range(10): s.body(DYNAMIC, 0.01 * i, .5 + i * 1.02); s.box(.5, .5)
    yield "pyramid", large_pyramid(8)
    yield "chain", (s := Flat()); a = s.body(STATIC, 0, 0)
    for i in range(12):
        b = s.body(DYNAMIC, i + .5, 0); s.box(.5, .1); s.joint(HINGE, a, b, (0, 0) if i == 0 else (.5, 0), (-.5, 0)); a = b
    yield "hinge_all", (s := Flat()); a = s.body(STATIC, 0, 0); b = s.body(DYNAMIC, 1, 0); s.box(1, .1)
    s.joint(HINGE, a, b, (0, 0), (-1, 0), limits=(-1, 1), motor=(2, 30), spring=(2, .5, .3))
    yield "slider_all", (s := Flat()); a = s.body(STATIC, 0, 0); b = s.body(DYNAMIC, 1, 0); s.box(.5, .5)
    s.joint(SLIDER, a, b, (0, 0), (0, 0), aa=.5, ab=.5, limits=(-2, 2), motor=(1, 3), spring=(1, .5, .3))
    yield "distance_all", (s := Flat()); a = s.body(STATIC, 0, 0); b = s.body(DYNAMIC, 2, 0); s.box(.5, .5)
    s.joint(DISTANCE, a, b, (0, 0), (.3, .2), length=2, limits=(1.5, 2.5), spring=(2, .5, 0))
    yield "rod", (s := Flat()); a = s.body(STATIC, 0, 0); b = s.body(DYNAMIC, 2, 0); s.box(.5, .5); s.joint(DISTANCE, a, b, (0, 0), (0, 0), length=2)
    yield "weld", (s := Flat()); a = s.body(STATIC, 0, 0)
    for i in range(4):
        b = s.body(DYNAMIC, i + .5, 0); s.box(.5, .1); s.joint(WELD, a, b, (0, 0) if i == 0 else (.5, 0), (-.5, 0), spring=(8, .7, 0) if i == 2 else None); a = b
    yield "fast", (s := Flat()); s.body(STATIC, 0, 0); s.segment((0, -50), (0, 50)); s.body(DYNAMIC, -10, 0, v=(250, 3), w=5); s.box(.2, .1)
    s.body(DYNAMIC, -10, 5, v=(250, 3), w=5); s.circle(.1)
    yield "platform", (s := Flat()); s.body(KINEMATIC, 0, 0, v=(1, .5)); s.box(3, .2); s.body(DYNAMIC, 0, .8); s.box(.5, .5)
    yield "wheel_all", (s := Flat()); a = s.body(STATIC, 0, 0); b = s.body(DYNAMIC, .3, .1); s.circle(.5)
    s.joint(WHEEL, a, b, (0, 0), (0, 0), aa=1.4, limits=(-.5, .5), motor=(5, 3), spring=(2, .3, 0))
    yield "car", (s := Flat()); s.body(STATIC, 0, 0); s.segment((-20, 0), (200, 0)); s.segment((5, 0), (9, 1)); c = s.body(DYNAMIC, 0, 1.2); s.box(1.5, .3)
    for x in (-1, 1):
        b = s.body(DYNAMIC, x, .6); s.circle(.4, f=1.5); s.joint(WHEEL, c, b, (x, -.6), (0, 0), aa=math.pi / 2, limits=(-.3, .3), motor=(-15, 5), spring=(4, .7, 0))
    yield "settle", mix(60, sleep=True)
    yield "ray_field", rays(3000)


def small3():
    floor = lambda s: (s.body(STATIC, (0, -1, 0)), s.box(20, 1, 20))
    tilt = turned((1, .5, .3), .4)
    yield "fall", (s := Solid()); s.body(DYNAMIC, (0, 100, 0), v=(3, 0, 1), w=(1, 2, 3)); s.box(.5, .3, .2, (.2, .1, 0))
    yield "tumble", (s := Solid(gravity=(0, 0, 0))); s.body(DYNAMIC, (0, 0, 0), w=(.01, 0, 6)); s.box(.5, .1, .25)
    yield "drop", (s := Solid()); floor(s); s.body(DYNAMIC, (0, 2, 0), tilt); s.box(.5, .5, .5)
    yield "ball_drop", (s := Solid()); floor(s); s.body(DYNAMIC, (0, 2, 0), v=(2, 0, 1)); s.sphere(.5)
    yield "capsule_drop", (s := Solid()); floor(s); s.body(DYNAMIC, (0, 2, 0), tilt); s.capsule((-.5, 0, 0), (.5, 0, 0), .25)
    yield "capsules", (s := Solid())
    s.body(STATIC, (0, 0, 0)); s.capsule((-5, 0, 0), (5, 0, 0), .5); s.body(DYNAMIC, (.2, 2, .1), turned((0, 1, 0), .4)); s.capsule((-.5, 0, 0), (.5, 0, 0), .25)
    yield "hull_drop", (s := Solid()); floor(s); s.body(DYNAMIC, (0, 2, 0)); s.hull(ball_points(random.Random(4), 12, .5))
    yield "slide", (s := Solid()); q = turned((0, 0, 1), .5); s.body(STATIC, (0, 0, 0), q); s.box(50, 1, 50)
    s.body(DYNAMIC, (-1.5 * math.sin(.5), 1.5 * math.cos(.5), 0), q); s.box(.5, .5, .5, f=.3)
    yield "spin", (s := Solid()); floor(s); s.body(DYNAMIC, (0, .25, 0), w=(0, 6, 0)); s.box(.5, .25, .5)
    yield "bounce", (s := Solid()); floor(s); s.body(DYNAMIC, (0, 4, 0), v=(1, 0, 0)); s.sphere(.5, e=.7)
    yield "stack", (s := Solid()); floor(s)
    for i in range(8): s.body(DYNAMIC, (.01 * i, .5 + i * 1.02, 0)); s.box(.5, .5, .5)
    yield "pyramid", large_pyramid3(6)
    yield "chain", (s := Solid()); a = s.body(STATIC, (0, 0, 0))
    for i in range(10):
        b = s.body(DYNAMIC, (i + .5, 0, 0)); s.box(.5, .1, .1); s.joint(BALL, a, b, (0, 0, 0) if i == 0 else (.5, 0, 0), (-.5, 0, 0)); a = b
    yield "ball_all", (s := Solid()); a = s.body(STATIC, (0, 0, 0)); b = s.body(DYNAMIC, (0, 0, 1)); s.box(.2, .3, 1, f=0)
    s.joint(BALL, a, b, (0, 0, 0), (0, 0, -1), limits=(-.2, .3), cone=(.5,), spring=(1, .5, 0))
    yield "hinge_all", (s := Solid()); a = s.body(STATIC, (0, 0, 0)); b = s.body(DYNAMIC, (1, 0, 0)); s.box(1, .1, .3)
    s.joint(HINGE, a, b, (0, 0, 0), (-1, 0, 0), limits=(-1, 1), motor=(2, 30), spring=(2, .5, .3))
    yield "slider_all", (s := Solid()); a = s.body(STATIC, (0, 0, 0)); b = s.body(DYNAMIC, (1, 0, 0)); s.box(.5, .5, .5); q = turned((0, .2, 1), .5)
    s.joint(SLIDER, a, b, qa=q, qb=q, limits=(-2, 2), motor=(1, 3), spring=(1, .5, .3))
    yield "distance_all", (s := Solid()); a = s.body(STATIC, (0, 0, 0)); b = s.body(DYNAMIC, (2, 0, 0)); s.box(.5, .5, .5)
    s.joint(DISTANCE, a, b, (0, 0, 0), (.3, .2, .1), length=2, limits=(1.5, 2.5), spring=(2, .5, 0))
    yield "rod", (s := Solid()); a = s.body(STATIC, (0, 0, 0)); b = s.body(DYNAMIC, (2, 0, 0)); s.box(.5, .5, .5); s.joint(DISTANCE, a, b, length=2)
    yield "weld", (s := Solid()); a = s.body(STATIC, (0, 0, 0))
    for i in range(4):
        b = s.body(DYNAMIC, (i + .5, 0, 0)); s.box(.5, .1, .1); s.joint(WELD, a, b, (0, 0, 0) if i == 0 else (.5, 0, 0), (-.5, 0, 0), spring=(8, .7, 0) if i == 2 else None); a = b
    yield "fast", (s := Solid(gravity=(0, 0, 0))); s.body(STATIC, (0, 0, 0)); s.box(.05, 50, 50); s.body(DYNAMIC, (-10, 0, 0), v=(250, 3, 0), w=(0, 0, 5)); s.box(.2, .1, .1)
    s.body(DYNAMIC, (-10, 5, 0), v=(250, 3, 0), w=(5, 0, 0)); s.sphere(.1)
    yield "platform", (s := Solid()); s.body(KINEMATIC, (0, 0, 0), v=(1, .5, 0)); s.box(3, .2, 3); s.body(DYNAMIC, (0, .8, 0)); s.box(.5, .5, .5)
    yield "wheel_all", (s := Solid()); a = s.body(STATIC, (0, 0, 0)); b = s.body(DYNAMIC, (.1, .2, 0)); s.capsule((0, 0, -.1), (0, 0, .1), .5); q = turned((0, 0, 1), 1.4)
    s.joint(WHEEL, a, b, qa=q, limits=(-.5, .5), motor=(5, 3), spring=(2, .3, 0), steer=(.4, 3, .7, 50))
    yield "wheel_straight", (s := Solid()); a = s.body(STATIC, (0, 0, 0)); b = s.body(DYNAMIC, (.1, .2, 0), w=(0, .5, 0)); s.box(.5, .4, .1); s.joint(WHEEL, a, b, qa=q, motor=(5, 3), spring=(2, .3, 0))
    # All its wheels steer, since Box3D 0.1.0 applies the motor of a wheel that does not steer twice.
    yield "car", (s := Solid()); floor(s); c = s.body(DYNAMIC, (0, 1.1, 0)); s.box(1.5, .3, .6)
    for x in (-1, 1):
        for z in (-.8, .8):
            b = s.body(DYNAMIC, (x, .5, z)); s.sphere(.4, f=1.5)
            s.joint(WHEEL, c, b, (x, -.6, z), qa=turned((0, 0, 1), math.pi / 2), limits=(-.3, .3), motor=(-8, 5), spring=(4, .7, 0), steer=(.3 if x > 0 else 0, 5, 1, 1000))
    plate = [0.0] * 441
    for name, lay in (("mesh", lambda s, h: s.mesh(*grid(21, 21, 1, h))), ("heights", lambda s, h: s.heights(21, 21, 1, h))):
        for what, add in (("box", lambda: s.box(.5, .5, .5)), ("ball", lambda: s.sphere(.5)), ("capsule", lambda: s.capsule((-.5, 0, 0), (.5, 0, 0), .25)), ("hull", lambda: s.hull(ball_points(random.Random(4), 12, .5)))):
            s = Solid(); s.body(STATIC, (-10, 0, -10)); lay(s, plate); s.body(DYNAMIC, (.21, .8, .32), turned((1, .5, .3), .1), v=(1, 0, .4)); add()
            yield f"{name}_{what}", s
    yield "mesh_slope", (s := Solid()); q = turned((0, 0, 1), .4); s.body(STATIC, (0, 0, 0), q); p, t = grid(41, 41, 1, [0.0] * 1681); s.mesh([(x - 20, y, z - 20) for x, y, z in p], t)
    s.body(DYNAMIC, (-.505 * math.sin(.4), .505 * math.cos(.4), 0), q); s.box(.5, .5, .5, f=.3)
    yield "mesh_stack", (s := Solid()); s.body(STATIC, (-10, 0, -10)); s.mesh(*grid(21, 21, 1, plate))
    for i in range(6): s.body(DYNAMIC, (.01 * i + .13, .51 + i * 1.02, .17)); s.box(.5, .5, .5)
    yield "mesh_fast", (s := Solid(gravity=(0, 0, 0))); s.body(STATIC, (-10, 0, -10)); s.mesh(*grid(21, 21, 1, plate)); s.body(DYNAMIC, (0.1, 10, .2), v=(0, -250, 0)); s.sphere(.1)
    yield "hills", (s := Solid()); s.body(STATIC, (-10, 0, -10)); s.heights(41, 41, .5, hills(41, 41, .5, .7))
    for i in range(36): s.body(DYNAMIC, (i % 6 * 2 - 5, 2, i // 6 * 2 - 5)); some_solid(s, random.Random(i), i % 4)
    yield "settle", mix3(60, 4, sleep=True)
    yield "ray_field", rays3(3000, 3000, 25)


BIG = {"large_pyramid": (large_pyramid, 500), "many_pyramids": (many_pyramids, 200), "joint_grid": (joint_grid, 500),
       "tumbler": (tumbler, 750), "mix": (mix, 600), "sleep": (asleep, 500), "rays": (rays, 10)}

BIG3 = {"large_pyramid": (large_pyramid3, 500), "many_pyramids": (many_pyramids3, 200), "joint_grid": (joint_grid3, 500),
        "washer": (washer, 500), "mix": (mix3, 600), "heights": (terrain, 600), "mesh": (lambda: terrain(as_mesh=True), 600), "sleep": (asleep3, 500), "rays": (rays3, 10)}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, (make, _) in BIG.items(): make().save(f"{out}/{name}.2d")
    for name, scene in list(small()): scene.save(f"{out}/s_{name}.2d")
    for name, (make, _) in BIG3.items(): make().save(f"{out}/{name}.3d")
    for name, scene in list(small3()): scene.save(f"{out}/s_{name}.3d")
