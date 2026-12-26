# Benchmarks

Against Box2D v3.2.0 and Box3D v0.1.0, from which these packages took their methods. The same scene
files, the same 60 steps a second with 4 substeps, the same number of threads.

**In short:** on one thread `physics3` needs 0.49 to 0.85 of the time of Box3D. The main reason in
the scenes with contacts is the width of the vectors: these packages are built for AVX2 with fused
multiply-add and solve eight contacts at a time, while Box3D 0.1.0 uses SSE2 and solves four. With 8
threads the lead shrinks to 0.65 to 0.81, and on terrain it is gone (0.92 and 0.99), because Box3D
gains more from threads. `physics2` needs 1.2 to 1.5 times as long as Box2D, which has an AVX2 solver
as well, on one thread and 1.3 to 2.2 times as long on eight; only its ray casts are faster, at 0.88
of the time.

## 2D

| scene | physics2, µs per step | Box2D, µs per step | ratio | p99 | Box2D p99 |
|---|---|---|---|---|---|
| large_pyramid | 1,832 (1,709 to 1,961) | 1,474 (1,349 to 1,577) | 1.27 | 2,715 | 1,936 |
| many_pyramids | 10,355 (8,403 to 16,605) | 6,701 (5,754 to 7,019) | 1.50 | 19,766 | 10,198 |
| joint_grid | 5,104 (4,766 to 5,603) | 3,987 (3,860 to 4,927) | 1.23 | 7,482 | 6,509 |
| tumbler | 1,258 (1,161 to 1,600) | 887 (842 to 1,094) | 1.42 | 2,003 | 1,368 |
| mix | 1,588 (1,575 to 2,251) | 1,226 (1,077 to 1,411) | 1.41 | 3,127 | 2,577 |
| sleep | 94.9 (88.4 to 100) | 80 (73.7 to 92.3) | 1.18 | 1,451 | 1,145 |
| rays (ns per ray) | 545 (474 to 575) | 626 (538 to 633) | 0.88 |  |  |

| scene | bodies | awake | touching | Box2D touching | boxes close | Box2D boxes close | MB | Box2D MB | allocations |
|---|---|---|---|---|---|---|---|---|---|
| large_pyramid | 5051 | 5050 and 5050 | 14950 | 14950 | 14950 | 14950 | 11.5 | 19.9 | 0 |
| many_pyramids | 22001 | 22000 and 22000 | 58000 | 58000 | 58000 | 58000 | 45.3 | 76.3 | 0 |
| joint_grid | 10000 | 9993 and 9993 | 0 | 0 | 0 | 0 | 20.8 | 22.7 | 1 |
| tumbler | 2027 | 2026 and 2026 | 3853 | 3951 | 9096 | 8508 | 6.3 | 7.4 | 0 |
| mix | 5001 | 5000 and 5000 | 9974 | 9994 | 15222 | 15259 | 10.7 | 14.1 | 0 |
| sleep | 10001 | 0 and 0 | 10000 | 0 | 10000 | 10000 | 15.9 | 25.1 | 0 |
| rays (9472 and 9443 rays hit) | 10000 | 0 and 0 | 0 | 0 | 0 | 0 | 7.0 | 9.2 | 0 |

With more threads, µs per step of physics2 and Box2D, the ratio in brackets:

| scene | 1 thread | 2 threads | 4 threads | 8 threads |
|---|---|---|---|---|
| large_pyramid | 1,832 and 1,474 (1.27) | 1,465 and 793 (1.80) | 1,046 and 557 (1.79) | 773 and 418 (1.85) |
| many_pyramids | 10,355 and 6,701 (1.50) | 7,097 and 3,939 (2.03) | 4,673 and 2,541 (1.90) | 3,274 and 1,516 (2.22) |
| joint_grid | 5,104 and 3,987 (1.23) | 3,276 and 2,100 (1.52) | 2,192 and 1,341 (1.57) | 1,499 and 908 (1.65) |
| tumbler | 1,258 and 887 (1.42) | 1,244 and 687 (1.81) | 1,037 and 523 (1.91) | 814 and 401 (2.01) |
| mix | 1,588 and 1,226 (1.41) | 1,467 and 902 (1.68) | 1,039 and 640 (1.58) | 862 and 518 (1.66) |
| sleep | 94.9 and 80 (1.18) | 73.1 and 47.1 (1.43) | 59.2 and 32.7 (1.40) | 39.8 and 28.7 (1.34) |

## 3D

| scene | physics3, µs per step | Box3D, µs per step | ratio | p99 | Box3D p99 |
|---|---|---|---|---|---|
| large_pyramid | 3,414 (3,371 to 3,842) | 7,375 (6,808 to 7,880) | 0.50 | 4,104 | 10,087 |
| many_pyramids | 9,592 (8,903 to 12,508) | 20,955 (18,536 to 22,899) | 0.49 | 11,495 | 28,169 |
| joint_grid | 9,014 (8,336 to 9,834) | 10,469 (10,048 to 10,725) | 0.85 | 11,638 | 12,528 |
| washer | 12,759 (10,684 to 14,938) | 22,534 (20,477 to 24,688) | 0.57 | 23,886 | 35,609 |
| mix | 7,336 (7,184 to 7,722) | 13,006 (11,357 to 17,516) | 0.56 | 13,881 | 24,197 |
| heights | 8,286 (7,893 to 8,447) | 16,488 (15,180 to 17,546) | 0.51 | 17,311 | 23,496 |
| mesh | 7,952 (7,405 to 9,699) | 15,662 (15,089 to 16,210) | 0.53 | 18,585 | 22,382 |
| sleep | 241 (238 to 253) | 448 (439 to 502) | 0.53 | 3,701 | 7,293 |
| rays (ns per ray) | 1,405 (1,366 to 1,493) | 1,704 (1,580 to 1,776) | 0.84 |  |  |

| scene | bodies | awake | touching | Box3D touching | boxes close | Box3D boxes close | MB | Box3D MB | allocations |
|---|---|---|---|---|---|---|---|---|---|
| large_pyramid | 4096 | 4095 and 4095 | 12105 | 12105 | 12105 | 12105 | 16.2 | 19.2 | 0 |
| many_pyramids | 10781 | 10780 and 10780 | 28420 | 28420 | 28420 | 28420 | 37.6 | 49.2 | 0 |
| joint_grid | 10000 | 9900 and 9900 | 0 | 0 | 0 | 0 | 36.3 | 38.0 | 0 |
| washer | 8002 | 8001 and 8001 | 13164 | 12229 | 48755 | 43785 | 44.7 | 39.3 | 26 |
| mix | 5001 | 5000 and 5000 | 14664 | 14199 | 39191 | 51546 | 45.1 | 38.3 | 0 |
| heights | 5001 | 5000 and 5000 | 11110 | 10792 | 16888 | 18319 | 43.7 | 39.2 | 1 |
| mesh | 5001 | 5000 and 5000 | 11092 | 10794 | 16870 | 18406 | 48.3 | 43.3 | 1 |
| sleep | 10126 | 0 and 0 | 10125 | 0 | 10125 | 10125 | 24.2 | 32.0 | 0 |
| rays (2219 and 2192 rays hit) | 10000 | 0 and 0 | 0 | 0 | 0 | 0 | 24.1 | 22.6 | 0 |

With more threads, µs per step of physics3 and Box3D, the ratio in brackets:

| scene | 1 thread | 2 threads | 4 threads | 8 threads |
|---|---|---|---|---|
| large_pyramid | 3,414 and 7,375 (0.50) | 2,179 and 4,100 (0.60) | 1,398 and 2,497 (0.67) | 1,041 and 1,705 (0.69) |
| many_pyramids | 9,592 and 20,955 (0.49) | 5,382 and 10,109 (0.58) | 3,194 and 5,152 (0.62) | 2,423 and 3,232 (0.65) |
| joint_grid | 9,014 and 10,469 (0.85) | 4,964 and 5,660 (0.86) | 2,671 and 3,082 (0.94) | 1,972 and 2,225 (0.81) |
| washer | 12,759 and 22,534 (0.57) | 7,547 and 13,595 (0.56) | 4,582 and 7,675 (0.60) | 3,572 and 4,698 (0.76) |
| mix | 7,336 and 13,006 (0.56) | 4,698 and 8,150 (0.59) | 2,759 and 4,165 (0.70) | 1,977 and 2,758 (0.72) |
| heights | 8,286 and 16,488 (0.51) | 5,418 and 9,547 (0.56) | 4,516 and 5,206 (0.91) | 3,022 and 3,134 (0.92) |
| mesh | 7,952 and 15,662 (0.53) | 5,380 and 9,685 (0.55) | 4,449 and 4,708 (0.96) | 2,814 and 2,901 (0.99) |
| sleep | 241 and 448 (0.53) | 138 and 240 (0.59) | 87.5 and 139 (0.63) | 67.3 and 90.1 (0.71) |

The time is the mean over all steps of a run: the median of 5 runs, and the fastest and slowest in
brackets. The ratio is the median of the ratios of neighbouring runs. p99 is the time that one step
in a hundred exceeds. "Boxes close" are pairs of shapes whose bounding boxes overlap, which are kept
to be tested. "Allocations" counts those of the second half of the steps; the 26 in the washer
come from lists that still grow there, and so do the single ones. A shape that touches a mesh in several
places counts as one touching pair.

## Scenes

| | 2D | 3D | steps |
|---|---|---|---|
| large_pyramid | one pyramid, 100 rows | 90 rows | 500 |
| many_pyramids | 400 pyramids of 10 rows | 196 | 200 |
| joint_grid | 100 by 100 circles, each joined to its neighbours | the same with spheres | 500 |
| tumbler, washer | 2,025 boxes in a turning box | 8,000 boxes in a turning drum | 750, 500 |
| mix | 5,000 shapes of every kind rain into a bin | the same | 600 |
| sleep | 2,000 stacks of 5 boxes come to rest and sleep | 2,025 stacks | 500 |
| heights | | 5,000 balls, boxes, capsules and hulls fall on hills, a height field of 80,000 triangles, and roll into the valleys | 600 |
| mesh | | the same hills as a triangle mesh | 600 |
| rays | 10,000 rays of 60 m through 10,000 shapes | the same | |

Once everything sleeps, a step takes 0.1 to 0.3 µs in all of them; the clock counts in tenths of a
microsecond. Box2D and Box3D count sleeping contacts as not touching. The first five
follow the benchmark scenes of the two engines.

## Is it the same work?

`bench/compare.py` runs 23 small scenes in 2D and 38 in 3D in both engines and compares each body at
each of 300 steps; CI repeats it. Within the first second no body is more than 1 cm apart, with two
exceptions: bodies that hit a wall at 250 m/s, and 60 solids falling into one heap in 3D, where the
order of corners soon decides everything. There the mean height at the end agrees within 1 cm. The
same goes for boxes and hulls that tumble onto a mesh, and for 36 bodies on hills, which roll into other
valleys: their mean height differs by 8 cm. Balls on a mesh agree exactly. Most
scenes agree to a millimetre. Of the rays that start outside a shape, all agree
within 2 cm in 3D. In 2D 21 of 2,845 do not: they graze rounded shapes, which Box2D hits up to 5 mm
deep and these packages at the surface.

On the terrain of 80,000 triangles the mean height above the ground agrees within 7 mm for each kind of
shape, and nothing had fallen through.

The wheel joint of Box3D 0.1.0 applies the motor's impulse twice when a substep begins, unless the wheel
can be steered. The scene with a car therefore steers all four wheels.

In the big scenes the number of touching pairs differs by 0 to 8 %, because heaps settle
differently. Pairs of close boxes differ by up to 24 % in 3D.

## Memory

| bytes, about | 2D | 3D |
|---|---|---|
| a body with one box | 610 | 700 |
| a pair of close shapes | 210 | 370 |
| the same while it touches and is awake | 380 | 790 |
| a joint | 400 | 700 |

Lists double when they are full, so a world can hold up to twice that. The tables above have what
`World.bytes` returns at the end of a scene, spare room included.

## Conditions

Windows 11, Intel i7-14700KF, 26 December 2026. Every program runs alone in turn, on 1, 2, 4 and
8 threads, the order swapped each round, at high priority and kept on the logical processors 0 to 15, the fast cores. The PC was
otherwise in normal use, which the slowest runs show.

Blood 0.0.23, `--release`, for its default processor x86-64-v3 (AVX2). Box2D and Box3D: Clang from
Visual Studio 2026, `-O2 -DNDEBUG`. Box2D chooses its AVX2 solver itself; Box3D has SSE2 only. With more
than one thread both use their own scheduler, and these packages `std.tasks`.
Compiled for x86-64-v3 as well, Box3D was 1 to 6 % faster and Box2D the same or slower; `-O3` made
Box3D 6 to 10 % slower.

Built for older processors (`BLOOD_CPU=x86-64`), these packages take up to 10 times as long
(pyramids 7 to 10 times, the mix 1.3 to 1.7 times), because each fused multiply-add becomes a call.

## Run it yourself

```sh
python bench/scenes.py scenes
blood build bench.main --release -o ours.exe
# build bench/box2d.c and bench/box3d.c with the sources of the two engines, see .github/workflows/test.yml
python bench/compare.py scenes ours.exe box2d.exe 2d
python bench/run.py scenes ours.exe box2d.exe box3d.exe
```

## What was tried

From shorter runs during development.

- **Contacts eight at a time** in the solver, with bodies stored as rows of eight numbers. Loading
  them took as long as solving them until the shuffles were kept apart by an addition of zero, which
  saved 8 % in 3D; in 2D it cost 4 % and is left out there.
- **Fused multiply-add** saved 6 to 8 % of the solver.
- **Rebuilding the box tree** when boxes have grown four times as often as there are leaves, instead
  of after every step: with 5,000 falling boxes 0.41 ms became 0.08 ms, and finding pairs in the
  looser tree took 0.04 ms more.
- **Finding pairs** by walking the tree against itself instead of one query for each moved shape,
  an idea of Box2D 3.2.
- **Joint arms** kept between the passes of a substep instead of worked out three times.
- **Joints by colour** and their data side by side: the net of joints in 3D went from 14.4 to 8.3 ms
  on one thread. Vector operations that were calls into another part of the program and are now
  always inlined did most of it, and gave the other 3D scenes 5 to 25 %.
- **Threads that wait** for the next colour spin and then leave. Putting them to sleep in between
  cost up to 15 ms each time on Windows, more than the whole step.
- **The row of the static bodies** in the solver was written by every contact with the ground, always
  with the same zeros. Leaving that out saved 6 to 10 % on terrain with 2 and 4 threads.
- **Few bodies** are faster on one thread: 250 falling boxes and balls took 0.06 ms on one thread and
  0.10 ms on four in 2D. So `step_with` uses one thread below 4,096 bodies, contacts and joints.
