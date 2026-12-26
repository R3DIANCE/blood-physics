# blood-physics

Rigid bodies for [Blood](https://blood-lang.org/), in 2D and in 3D. Two packages with the same way
of doing things, so that a project pays only for the one it uses.

![Shapes rain on a hinged bridge, a pyramid and a driven wheel](docs/2d.gif)
![Shapes tumble down stairs while a ball on a chain swings through a wall](docs/3d.gif)

Both pictures were drawn from what the packages computed ([`bench/demo.py`](bench/demo.py)).

**Based on [Box2D](https://github.com/erincatto/box2d) and [Box3D](https://github.com/erincatto/box3d)
by Erin Catto** (MIT). The solver, the joints and the collision of flat faces are his methods,
written anew in Blood; [THIRD_PARTY.md](THIRD_PARTY.md) has the licences. This is a separate project
that he neither made nor endorses.

## Install

| 2D | 3D |
|---|---|
| `blood pkg add github:R3DIANCE/blood-physics@v0.4.2 --path physics2` | `blood pkg add github:R3DIANCE/blood-physics@v0.4.2 --path physics3` |

and beside either of them

```sh
blood pkg add github:R3DIANCE/blood-physics@v0.4.2 --path core --name physics
blood pkg add math
```

`physics` has the handles, filters and surfaces that 2D and 3D share. `math` comes with Blood and has
the vectors.

## A first world

```blood
fn main() needs { std.sys.Stdio } fails { physics.Refused, std.sys.IoError } {
    let w = physics2.World.new(physics2.WorldDef {})

    let ground = w.add_body(physics2.BodyDef { kind: .Static })?
    let _ = w.add_shape(ground, physics2.segment(math.Vec2 { x: -50.0, y: 0.0 }, math.Vec2 { x: 50.0, y: 0.0 }), physics2.ShapeDef {})?

    let ball = w.add_body(physics2.BodyDef { pose: physics2.Pose { p: math.Vec2 { x: 0.0, y: 5.0 } } })?
    let bouncy = physics.Surface { restitution: 0.5 }
    let _ = w.add_shape(ball, physics2.circle(0.5), physics2.ShapeDef { surface: bouncy, hit_events: true })?

    for i in 0..180u64 {
        // The same time every step. A game loop calls this as often as real time has moved on.
        let _ = w.step(1.0 / 60.0)
        for hit in w.events.hits { std.sys.Stdio.write_out("step ${i}: hit at ${hit.speed} m/s\n")? }
    }
    if w.body(ball) is .Some(b) { std.sys.Stdio.write_out("height ${b.pose.p.y}, awake ${b.is_awake}\n")? }
}
```

More programs, all of them run by CI: [2D](physics2/README.md), [3D](physics3/README.md), and
[bodies beside the components of blood-ecs](examples/ecs/main.blood).

## Several threads

`step_with` does the work of `step` on a pool of threads, with the same result to the last bit.
`physics2` and `physics3` themselves may not start threads. A small package beside them does, and only
who adds it grants the capability for it (`threads3` for 3D):

```sh
blood pkg add github:R3DIANCE/blood-physics@v0.4.2 --path threads2 --caps=Scheduler
```

```blood
fn main() needs { std.sys.Stdio } fails { physics.Refused, std.sys.IoError } {
    let w = physics2.World.new(physics2.WorldDef {})
    let ground = w.add_body(physics2.BodyDef { kind: .Static })?
    let _ = w.add_shape(ground, physics2.segment(math.Vec2 { x: -50.0, y: 0.0 }, math.Vec2 { x: 50.0, y: 0.0 }), physics2.ShapeDef {})?
    for i in 0..1000u64 {
        let p = math.Vec2 { x: (i % 40).to_f32() - 20.0, y: 1.0 + (i / 40).to_f32() }
        let b = w.add_body(physics2.BodyDef { pose: physics2.Pose { p: p } })?
        let _ = w.add_shape(b, physics2.box(0.4, 0.4), physics2.ShapeDef {})?
    }
    provide { std.tasks.PoolTasks, threads2.Pool } {
        // At most this many threads. Keep the crew: it holds the lists they work with.
        let crew = physics2.Crew.new(8)
        for _ in 0..120u64 { let _ = w.step_with(mut crew, 1.0 / 60.0) }
    }
    std.sys.Stdio.write_out("${w.counts().touching} pairs touch\n")?
}
```

The program's own `package.blood` needs `.Scheduler` in `caps` too. It pays from about 1,000 awake bodies on in 2D and 500 in 3D. A step with less work, counted against
`Crew.least`, stays on one thread by itself. Threads that wait spin for up to a millisecond, so give
it fewer threads than the PC has cores if other work runs beside it.

## What it does

| | physics2 | physics3 |
|---|---|---|
| Shapes | circle, capsule, convex polygon of up to 8 corners with or without rounding, segment, chain | sphere, capsule, box, convex hull of up to 64 corners, triangle mesh, height field |
| Several shapes on a body | yes | yes |
| Bodies | static, kinematic, dynamic; damping, gravity scale, fixed rotation, own mass | the same |
| Surfaces | friction, restitution, rolling resistance, conveyor belts | the same |
| Joints | distance, hinge, slider, weld, motor, wheel | distance, hinge, ball, slider, weld, motor, wheel with steering |
| In joints | limits, motors, springs, softness, force and torque | the same, and a cone limit for the ball |
| Fast bodies | stop at static shapes; bullets stop at everything but other bullets | the same |
| Events | contact begin and end, hard hits, sensor begin and end, fell asleep | the same |
| Questions | ray cast (first or all), shape cast, overlap with a shape, a box or a point, contacts of a body with their impulses | the same |
| Characters | `Mover`: walks, slides along walls, climbs steps and slopes, rides on platforms | the same |
| Filters | category and mask bits, groups; joined bodies do not collide unless asked to | the same |
| Sleep | by island | by island |
| Threads | up to 64, any number gives the same bits | the same |
| Debug drawing | you give a `Pen` that draws lines and circles | the same |

**Not there yet:** recording and replay, snapshots, joints that break by themselves. Meshes and height
fields belong to static bodies, have one surface for all their triangles and no holes. Sensors do not
catch bodies that pass through them within one step.

## Good to know

- **Units** are metres, kilograms, seconds and radians. Bodies between 10 cm and 10 m behave best.
  Shapes at rest may overlap by up to 5 mm; that is what keeps stacks quiet. On a mesh they rest up
  to 5 mm above it.
- **Step with a fixed time**, such as 1/60 s. The package reads no clock.
- **Handles** hold a generation. One that is out of date is harmless: questions return `.None`,
  changes return `false`, and it never reaches the next owner of the slot.
- **Bad input is refused**, not simulated: NaN, infinite or huge numbers, flat or tiny shapes and
  stale handles give a typed `physics.Refused`. Coordinates end at 100 km; the precision of `f32`
  gets coarse long before that, about 1 mm at 10 km.
- **Polygons keep every corner that matters:** no point ends up more than a thousandth of the
  size outside a polygon, and never more than 1 cm. What is less than 5 mm from its centre to a side is
  refused with `.BadShape`.
- **`tag`** on bodies, shapes and joints is a `u64` of yours, for example an entity.
- **Deterministic within one version:** the same calls give the same bits, in dev and release builds,
  for processors with and without AVX2, on Windows and Linux, on one thread or many. CI compares 73
  scenes with numbers written down once. `World.fingerprint` turns the state into one number to
  compare. **Another version may give other bits:** those of 0.4.0 differ from 0.3.0,
  0.4.1 joins the faces of a few nearly flat hulls differently, and 0.4.2 keeps corners of polygons that
  were dropped before. So everyone in a lockstep game, and
  whoever replays recorded input, needs the same version of all these packages. It was tested on x86-64
  only. Creating things in another order is another world.
- **No allocation** in a step once the world has reached its working size. `step_with` allocates a few
  small lists each time to hand out the work.
- **CPU:** Blood builds for x86-64 with AVX2 unless told otherwise. For older processors
  (`BLOOD_CPU=x86-64`) the results are the same and most steps take about a tenth longer, some up to a
  third. Up to 0.3.0 they took up to 10 times as long.
- **2D ground** is best a chain. Single segments are solid from both sides, so where two of them form a
  narrow valley a small shape can still be squeezed through: in one test 1 of 30,000 that were shot at
  them.

## Speed

The same scenes, time step and substeps as the originals, one thread unless stated, on an
i7-14700KF:

| | physics2 | Box2D 3.2.0 | physics3 | Box3D 0.1.0 |
|---|---|---|---|---|
| one pyramid: 5,050 boxes in 2D, 4,095 in 3D | 1.8 ms | 1.4 ms | 3.6 ms | 7.3 ms |
| the same on 8 threads | 0.64 ms | 0.41 ms | 1.0 ms | 1.6 ms |
| 5,000 shapes rain into a bin | 1.4 ms | 1.1 ms | 8.5 ms | 13.5 ms |
| the same on 8 threads | 0.66 ms | 0.46 ms | 2.1 ms | 3.2 ms |
| 5,000 shapes on hills of 80,000 triangles | | | 8.7 ms | 18.0 ms |
| the same on 8 threads | | | 2.1 ms | 2.8 ms |
| 10,000 bodies in a net of joints | 5.2 ms | 4.2 ms | 8.9 ms | 10.9 ms |
| the same on 8 threads | 1.4 ms | 0.82 ms | 2.2 ms | 2.0 ms |
| one ray through 10,000 shapes | 0.5 µs | 0.6 µs | 1.5 µs | 1.7 µs |

Other programs kept the PC busy meanwhile, so differences below about 10 % mean nothing.

So the 3D package is faster than Box3D, mainly because it solves eight contacts at a time with AVX2
where Box3D solves four with SSE2, and the 2D package is slower than Box2D. Both originals gain more
from threads. A body with a box takes about 0.6 KB in 2D and 0.7 KB in 3D, a touching pair 0.4 and
0.8 KB. [BENCHMARKS.md](BENCHMARKS.md) has every scene, the spread, the conditions and what was tried.

## Tests

- **Against Box2D and Box3D**, in CI: 61 small scenes, each body at each step.
- **Against slow and simple code:** distances, contact points, hulls, masses, ray casts, overlaps.
- **Against physics:** free fall, friction angle, pendulum, momentum, energy, bounce height, the
  weight under a tower.
- **Hulls of hard point sets:** balls, drums, cubes, grids, slabs, needles and clusters of nearly equal
  points, a few centimetres to 2 km across, of up to 503 points. Each hull must be closed and convex and
  hold its points.
- **Polygons of hard point sets:** slivers, needles, blades, points in nearly one line and nearly equal
  points, 4 cm to 2 km across and up to 25 km from the origin, against a hull made by trying every pair.
- **Needles** shot tip first at a thin wall at up to 390 m/s, in 2D and 3D, and dropped on their tips.
- **Random worlds** in which bodies, shapes and joints come, go, jump and change, with everything
  that must hold checked after every step.
- **Threads:** the same worlds on 1 to 40 threads, bit for bit.
- **Nothing gets through the ground:** bodies of every shape lie on hills for 600 steps, and small ones
  are shot at them at up to 250 m/s. After each step every centre has to be above the surface.
- Parts of the code were broken on purpose to see that a test notices.

```sh
blood check
blood test --release
```

## Licence

MIT, with the parts described in [THIRD_PARTY.md](THIRD_PARTY.md), also MIT.
