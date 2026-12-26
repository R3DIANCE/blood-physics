# Benchmarks

Against Box2D v3.2.0 and Box3D v0.1.0, from which these packages took their methods. The same scene
files, the same 60 steps a second with 4 substeps, the same number of threads.

**In short:** on one thread `physics3` needs 0.49 to 0.86 of the time of Box3D. The main reason in the
scenes with contacts is the width of the vectors: these packages are built for AVX2 with fused
multiply-add and solve eight contacts at a time, while Box3D 0.1.0 uses SSE2 and solves four. With 8 threads the lead shrinks to
0.70 to 0.83, because Box3D gains more from threads. `physics2` needs 1.3 to 1.5 times as long as
Box2D, which has an AVX2 solver as well, on one thread and 1.6 to 2.1 times as long on eight; only its
ray casts are faster, at 0.89 of the time.

## 2D

| scene | physics2, µs per step | Box2D, µs per step | ratio | p99 | Box2D p99 |
|---|---|---|---|---|---|
| large_pyramid | 1,865 (1,857 to 2,064) | 1,365 (1,323 to 1,447) | 1.40 | 2,532 | 2,049 |
| many_pyramids | 8,567 (7,975 to 11,310) | 5,582 (5,342 to 7,626) | 1.49 | 12,990 | 7,790 |
| joint_grid | 4,691 (4,431 to 5,622) | 3,634 (3,507 to 3,703) | 1.30 | 7,151 | 5,699 |
| tumbler | 1,184 (1,138 to 1,528) | 859 (812 to 890) | 1.36 | 1,746 | 1,312 |
| mix | 1,593 (1,510 to 2,265) | 1,117 (1,024 to 2,125) | 1.39 | 2,918 | 1,990 |
| sleep | 104 (100 to 107) | 79.8 (76.3 to 81.2) | 1.31 | 1,661 | 1,157 |
| rays (ns per ray) | 544 (517 to 569) | 623 (582 to 738) | 0.89 |  |  |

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
| large_pyramid | 1,865 and 1,365 (1.40) | 1,445 and 764 (2.01) | 873 and 516 (1.78) | 732 and 401 (1.88) |
| many_pyramids | 8,567 and 5,582 (1.49) | 5,156 and 2,919 (1.74) | 3,066 and 1,712 (1.82) | 2,420 and 1,168 (2.06) |
| joint_grid | 4,691 and 3,634 (1.30) | 2,831 and 1,939 (1.46) | 1,886 and 1,275 (1.48) | 1,431 and 819 (1.75) |
| tumbler | 1,184 and 859 (1.36) | 1,055 and 623 (1.68) | 827 and 473 (1.76) | 751 and 370 (1.98) |
| mix | 1,593 and 1,117 (1.39) | 1,373 and 815 (1.72) | 1,103 and 589 (1.87) | 878 and 467 (1.88) |
| sleep | 104 and 80 (1.31) | 74.8 and 47.9 (1.57) | 59.8 and 36.4 (1.49) | 48.3 and 29 (1.55) |

## 3D

| scene | physics3, µs per step | Box3D, µs per step | ratio | p99 | Box3D p99 |
|---|---|---|---|---|---|
| large_pyramid | 3,304 (3,241 to 3,505) | 6,879 (6,650 to 9,407) | 0.49 | 3,714 | 9,407 |
| many_pyramids | 9,446 (8,944 to 12,489) | 18,962 (18,432 to 30,112) | 0.49 | 12,163 | 28,012 |
| joint_grid | 8,256 (8,111 to 9,186) | 10,113 (9,808 to 10,696) | 0.84 | 10,309 | 14,464 |
| washer | 10,928 (10,788 to 12,156) | 20,629 (19,430 to 21,854) | 0.54 | 20,489 | 37,648 |
| mix | 6,913 (6,608 to 7,655) | 11,549 (10,936 to 12,918) | 0.60 | 12,704 | 19,867 |
| sleep | 235 (232 to 244) | 440 (430 to 451) | 0.54 | 3,574 | 6,898 |
| rays (ns per ray) | 1,424 (1,375 to 1,449) | 1,643 (1,630 to 1,735) | 0.86 |  |  |

| scene | bodies | awake | touching | Box3D touching | boxes close | Box3D boxes close | MB | Box3D MB | allocations |
|---|---|---|---|---|---|---|---|---|---|
| large_pyramid | 4096 | 4095 and 4095 | 12105 | 12105 | 12105 | 12105 | 16.1 | 19.2 | 0 |
| many_pyramids | 10781 | 10780 and 10780 | 28420 | 28420 | 28420 | 28420 | 37.5 | 49.2 | 0 |
| joint_grid | 10000 | 9900 and 9900 | 0 | 0 | 0 | 0 | 34.8 | 38.0 | 0 |
| washer | 8002 | 8001 and 8001 | 13164 | 12229 | 48755 | 43785 | 44.5 | 39.3 | 26 |
| mix | 5001 | 5000 and 5000 | 14664 | 14199 | 39191 | 51546 | 44.9 | 38.3 | 0 |
| sleep | 10126 | 0 and 0 | 10125 | 0 | 10125 | 10125 | 24.1 | 32.0 | 0 |
| rays (2219 and 2192 rays hit) | 10000 | 0 and 0 | 0 | 0 | 0 | 0 | 24.1 | 22.6 | 0 |

With more threads, µs per step of physics3 and Box3D, the ratio in brackets:

| scene | 1 thread | 2 threads | 4 threads | 8 threads |
|---|---|---|---|---|
| large_pyramid | 3,304 and 6,879 (0.49) | 2,332 and 3,879 (0.60) | 1,579 and 2,125 (0.67) | 1,047 and 1,461 (0.73) |
| many_pyramids | 9,446 and 18,962 (0.49) | 5,768 and 9,622 (0.59) | 3,426 and 5,094 (0.65) | 2,531 and 3,128 (0.70) |
| joint_grid | 8,256 and 10,113 (0.84) | 4,571 and 5,350 (0.84) | 2,559 and 3,120 (0.80) | 1,744 and 2,148 (0.83) |
| washer | 10,928 and 20,629 (0.54) | 7,176 and 11,793 (0.65) | 4,561 and 7,141 (0.61) | 3,469 and 4,264 (0.80) |
| mix | 6,913 and 11,549 (0.60) | 4,731 and 6,809 (0.69) | 3,138 and 3,821 (0.74) | 1,929 and 2,511 (0.78) |
| sleep | 235 and 440 (0.54) | 145 and 242 (0.61) | 94.9 and 143 (0.68) | 72.9 and 102 (0.79) |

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
- **Few bodies** are faster on one thread: 250 falling boxes and balls took 0.06 ms on one thread and
  0.10 ms on four in 2D. So `step_with` uses one thread below 4,096 bodies, contacts and joints.
