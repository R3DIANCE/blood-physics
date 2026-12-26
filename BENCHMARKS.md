# Benchmarks

Against Box2D v3.2.0 and Box3D v0.1.0, from which these packages took their methods. The same scene
files, the same 60 steps a second with 4 substeps, one thread each.

**In short:** `physics3` needs 0.48 to 0.87 of the time of Box3D, but 1.36 times as long with
10,000 bodies hanging in a net of joints. `physics2` needs 1.3 to 1.5 times as long as Box2D.

These are one-thread numbers. Box2D and Box3D can use several threads; these packages cannot yet, so
on a PC with many cores they get much further ahead.

## 2D

| scene | physics2, µs per step | Box2D, µs per step | ratio | p99 | Box2D p99 |
|---|---|---|---|---|---|
| large_pyramid | 1,911 (1,759 to 1,949) | 1,363 (1,291 to 1,495) | 1.36 | 2,607 | 1,782 |
| many_pyramids | 8,417 (7,833 to 9,019) | 5,548 (5,402 to 6,227) | 1.47 | 11,649 | 7,465 |
| joint_grid | 5,006 (4,967 to 6,011) | 3,505 (3,391 to 3,693) | 1.45 | 7,196 | 5,634 |
| tumbler | 1,183 (1,140 to 1,290) | 815 (792 to 868) | 1.45 | 1,565 | 1,008 |
| mix | 1,616 (1,538 to 1,717) | 1,124 (1,026 to 1,177) | 1.50 | 2,966 | 1,966 |
| sleep | 99.9 (93.6 to 102) | 77 (73.8 to 79.8) | 1.28 | 1,595 | 1,065 |
| rays (ns per ray) | 809 (746 to 816) | 585 (537 to 629) | 1.38 |  |  |

| scene | bodies | awake | touching | Box2D touching | boxes close | Box2D boxes close | MB | Box2D MB | allocations |
|---|---|---|---|---|---|---|---|---|---|
| large_pyramid | 5051 | 5050 and 5050 | 14950 | 14950 | 14950 | 14950 | 11.5 | 19.9 | 0 |
| many_pyramids | 22001 | 22000 and 22000 | 58000 | 58000 | 58000 | 58000 | 45.2 | 76.3 | 0 |
| joint_grid | 10000 | 9993 and 9993 | 0 | 0 | 0 | 0 | 20.6 | 22.7 | 1 |
| tumbler | 2027 | 2026 and 2026 | 3853 | 3951 | 9096 | 8508 | 6.2 | 7.4 | 0 |
| mix | 5001 | 5000 and 5000 | 9974 | 9994 | 15222 | 15259 | 10.7 | 14.1 | 0 |
| sleep | 10001 | 0 and 0 | 10000 | 0 | 10000 | 10000 | 15.9 | 25.1 | 0 |
| rays (9472 and 9443 rays hit) | 10000 | 0 and 0 | 0 | 0 | 0 | 0 | 6.9 | 9.2 | 0 |

## 3D

| scene | physics3, µs per step | Box3D, µs per step | ratio | p99 | Box3D p99 |
|---|---|---|---|---|---|
| large_pyramid | 3,471 (3,460 to 3,646) | 6,772 (6,640 to 7,218) | 0.52 | 4,224 | 8,143 |
| many_pyramids | 10,055 (9,584 to 14,196) | 21,436 (18,033 to 30,805) | 0.48 | 15,855 | 32,814 |
| joint_grid | 14,413 (13,516 to 16,584) | 10,741 (9,951 to 12,081) | 1.36 | 18,614 | 15,044 |
| washer | 14,298 (12,154 to 15,442) | 23,363 (20,058 to 27,632) | 0.56 | 23,659 | 41,843 |
| mix | 7,628 (6,656 to 8,622) | 12,401 (11,754 to 15,265) | 0.58 | 14,786 | 21,192 |
| sleep | 255 (249 to 307) | 461 (438 to 547) | 0.56 | 4,058 | 7,602 |
| rays (ns per ray) | 1,422 (1,385 to 1,531) | 1,680 (1,606 to 1,817) | 0.87 |  |  |

| scene | bodies | awake | touching | Box3D touching | boxes close | Box3D boxes close | MB | Box3D MB | allocations |
|---|---|---|---|---|---|---|---|---|---|
| large_pyramid | 4096 | 4095 and 4095 | 12105 | 12105 | 12105 | 12105 | 16.1 | 19.2 | 0 |
| many_pyramids | 10781 | 10780 and 10780 | 28420 | 28420 | 28420 | 28420 | 37.4 | 49.2 | 0 |
| joint_grid | 10000 | 9900 and 9900 | 0 | 0 | 0 | 0 | 34.6 | 38.0 | 0 |
| washer | 8002 | 8001 and 8001 | 13164 | 12229 | 48755 | 43785 | 44.4 | 39.3 | 26 |
| mix | 5001 | 5000 and 5000 | 14664 | 14199 | 39191 | 51546 | 44.8 | 38.3 | 0 |
| sleep | 10126 | 0 and 0 | 10125 | 0 | 10125 | 10125 | 24.0 | 32.0 | 0 |
| rays (2219 and 2192 rays hit) | 10000 | 0 and 0 | 0 | 0 | 0 | 0 | 24.0 | 22.6 | 0 |

The time is the mean over all steps of a run: the median of 5 runs, and the fastest and slowest in
brackets. The ratio is the median of the ratios of neighbouring runs. p99 is the time that one step
in a hundred exceeds. "Boxes close" are pairs of shapes whose bounding boxes overlap, which are kept
to be tested. "Allocations" counts those of the second half of the steps; the 26 in the washer
come from lists that still grow there, and so does the one in the joint grid.

## Scenes

| | 2D | 3D | steps |
|---|---|---|---|
| large_pyramid | one pyramid, 100 rows | 90 rows | 500 |
| many_pyramids | 400 pyramids of 10 rows | 196 | 200 |
| joint_grid | 100 by 100 circles, each joined to its neighbours | the same with spheres | 500 |
| tumbler, washer | 2,025 boxes in a turning box | 8,000 boxes in a turning drum | 750, 500 |
| mix | 5,000 shapes of every kind rain into a bin | the same | 600 |
| sleep | 2,000 stacks of 5 boxes come to rest and sleep | 2,025 stacks | 500 |
| rays | 10,000 rays of 60 m through 10,000 shapes | the same | |

Once everything sleeps, a step takes 0.1 to 0.3 µs in all of them; the clock counts in tenths of a
microsecond. Box2D and Box3D count sleeping contacts as not touching. The first five
follow the benchmark scenes of the two engines.

## Is it the same work?

`bench/compare.py` runs 21 small scenes in 2D and 23 in 3D in both engines and compares each body at
each of 300 steps; CI repeats it. Within the first second no body is more than 1 cm apart, with two
exceptions: bodies that hit a wall at 250 m/s, and 60 solids falling into one heap in 3D, where the
order of corners soon decides everything. There the mean height at the end agrees within 1 cm. Most
scenes agree to a millimetre. Of the rays that start outside a shape, all agree
within 2 cm in 3D. In 2D 21 of 2,845 do not: they graze rounded shapes, which Box2D hits up to 5 mm
deep and these packages at the surface.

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

Windows 11, Intel i7-14700KF, 26 December 2026. Every program runs alone in turn, the order swapped
each round, at high priority and kept on the logical processors 0 to 15, the fast cores. The PC was
otherwise in normal use, which the slowest runs show.

Blood 0.0.23, `--release`, for its default processor x86-64-v3 (AVX2). Box2D and Box3D: Clang from
Visual Studio 2026, `-O2 -DNDEBUG`. Box2D chooses its AVX2 solver itself; Box3D has SSE2 only.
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
