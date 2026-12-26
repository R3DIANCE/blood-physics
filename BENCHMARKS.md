# Benchmarks

Against Box2D v3.2.0 and Box3D v0.1.0, from which these packages took their methods. The same scene
files, the same 60 steps a second with 4 substeps, the same number of threads.

**In short:** on one thread `physics3` needs 0.44 to 0.89 of the time of Box3D. The main reason in
the scenes with contacts is the width of the vectors: these packages are built for AVX2 and solve
eight contacts at a time, while Box3D 0.1.0 uses SSE2 and solves four. With 8 threads the lead
shrinks to 0.54 to 0.83, because Box3D gains more from threads. `physics2` needs 1.1 to 1.3 times as
long as Box2D, which has an AVX2 solver as well, on one thread and 1.2 to 2.0 times as long on eight;
only its ray casts are faster, at 0.87 of the time.

**These numbers are noisy.** While they were taken, other programs used a median of 12 and up
to 27 of the 28 logical processors, and the PC did not get quiet. The programs took turns, so
the ratios can be trusted more than the times, and differences below about 10 % mean nothing.

## 2D

| scene | physics2, µs per step | Box2D, µs per step | ratio | p99 | Box2D p99 |
|---|---|---|---|---|---|
| large_pyramid | 1,787 (1,457 to 2,293) | 1,361 (1,288 to 1,494) | 1.20 | 2,852 | 1,880 |
| many_pyramids | 7,886 (7,633 to 12,948) | 6,781 (6,070 to 8,493) | 1.30 | 16,958 | 13,460 |
| joint_grid | 5,245 (4,800 to 5,490) | 4,233 (3,872 to 6,424) | 1.24 | 7,230 | 6,703 |
| tumbler | 1,103 (1,089 to 1,224) | 854 (850 to 1,009) | 1.27 | 1,766 | 1,251 |
| mix | 1,428 (1,384 to 1,619) | 1,130 (1,078 to 1,872) | 1.26 | 2,841 | 2,320 |
| sleep | 86.6 (78.3 to 91.6) | 75.9 (75.8 to 83.9) | 1.09 | 1,546 | 1,063 |
| rays (ns per ray) | 540 (490 to 657) | 619 (566 to 728) | 0.87 |  |  |

| scene | bodies | awake | touching | Box2D touching | boxes close | Box2D boxes close | MB | Box2D MB | allocations |
|---|---|---|---|---|---|---|---|---|---|
| large_pyramid | 5051 | 5050 and 5050 | 14950 | 14950 | 14950 | 14950 | 11.6 | 19.9 | 0 |
| many_pyramids | 22001 | 22000 and 22000 | 58000 | 58000 | 58000 | 58000 | 45.6 | 76.3 | 0 |
| joint_grid | 10000 | 9993 and 9993 | 0 | 0 | 0 | 0 | 20.9 | 22.7 | 1 |
| tumbler | 2027 | 2026 and 2026 | 3903 | 3951 | 9422 | 8508 | 6.3 | 7.4 | 0 |
| mix | 5001 | 5000 and 5000 | 10062 | 9994 | 15349 | 15259 | 14.3 | 14.1 | 0 |
| sleep | 10001 | 0 and 0 | 10000 | 0 | 10000 | 10000 | 16.1 | 25.1 | 0 |
| rays (9472 and 9443 rays hit) | 10000 | 0 and 0 | 0 | 0 | 0 | 0 | 7.1 | 9.2 | 0 |

With more threads, µs per step of physics2 and Box2D, the ratio in brackets:

| scene | 1 thread | 2 threads | 4 threads | 8 threads |
|---|---|---|---|---|
| large_pyramid | 1,787 and 1,361 (1.20) | 1,456 and 825 (1.70) | 1,148 and 594 (1.84) | 639 and 410 (1.56) |
| many_pyramids | 7,886 and 6,781 (1.30) | 5,781 and 3,904 (1.52) | 3,717 and 2,268 (1.74) | 2,312 and 1,370 (1.69) |
| joint_grid | 5,245 and 4,233 (1.24) | 2,923 and 2,435 (1.29) | 2,045 and 1,311 (1.51) | 1,350 and 815 (1.60) |
| tumbler | 1,103 and 854 (1.27) | 1,001 and 638 (1.57) | 763 and 506 (1.64) | 719 and 366 (1.96) |
| mix | 1,428 and 1,130 (1.26) | 1,166 and 831 (1.40) | 844 and 603 (1.43) | 658 and 463 (1.43) |
| sleep | 86.6 and 75.9 (1.09) | 62.3 and 54.2 (1.27) | 43.8 and 32.1 (1.29) | 36.3 and 29.2 (1.24) |

## 3D

| scene | physics3, µs per step | Box3D, µs per step | ratio | p99 | Box3D p99 |
|---|---|---|---|---|---|
| large_pyramid | 3,581 (3,418 to 3,830) | 7,313 (7,174 to 7,906) | 0.48 | 5,268 | 10,094 |
| many_pyramids | 10,869 (10,247 to 11,643) | 24,558 (22,422 to 27,719) | 0.44 | 19,293 | 37,322 |
| joint_grid | 8,864 (8,593 to 8,902) | 10,879 (10,398 to 11,502) | 0.82 | 11,504 | 13,651 |
| washer | 13,866 (12,491 to 14,183) | 22,754 (20,528 to 26,090) | 0.55 | 24,854 | 41,684 |
| mix | 8,523 (8,045 to 9,629) | 13,496 (12,825 to 14,370) | 0.63 | 15,245 | 23,375 |
| heights | 8,551 (8,021 to 11,055) | 17,726 (16,395 to 20,221) | 0.49 | 17,415 | 26,028 |
| mesh | 8,721 (8,562 to 9,841) | 18,013 (17,214 to 18,201) | 0.51 | 18,761 | 28,010 |
| sleep | 269 (231 to 307) | 483 (468 to 685) | 0.49 | 4,588 | 7,714 |
| rays (ns per ray) | 1,539 (1,380 to 1,923) | 1,734 (1,634 to 2,014) | 0.89 |  |  |

| scene | bodies | awake | touching | Box3D touching | boxes close | Box3D boxes close | MB | Box3D MB | allocations |
|---|---|---|---|---|---|---|---|---|---|
| large_pyramid | 4096 | 4095 and 4095 | 12105 | 12105 | 12105 | 12105 | 16.2 | 19.2 | 0 |
| many_pyramids | 10781 | 10780 and 10780 | 28420 | 28420 | 28420 | 28420 | 37.6 | 49.2 | 0 |
| joint_grid | 10000 | 9900 and 9900 | 0 | 0 | 0 | 0 | 36.3 | 38.0 | 0 |
| washer | 8002 | 8001 and 8001 | 12893 | 12229 | 48018 | 43785 | 44.7 | 39.3 | 23 |
| mix | 5001 | 5000 and 5000 | 14514 | 14199 | 39334 | 51546 | 45.1 | 38.3 | 0 |
| heights | 5001 | 5000 and 5000 | 11191 | 10792 | 16866 | 18319 | 43.7 | 39.2 | 1 |
| mesh | 5001 | 5000 and 5000 | 11122 | 10794 | 16857 | 18406 | 48.3 | 43.3 | 1 |
| sleep | 10126 | 0 and 0 | 10125 | 0 | 10125 | 10125 | 24.2 | 32.0 | 0 |
| rays (2219 and 2192 rays hit) | 10000 | 0 and 0 | 0 | 0 | 0 | 0 | 24.1 | 22.6 | 0 |

With more threads, µs per step of physics3 and Box3D, the ratio in brackets:

| scene | 1 thread | 2 threads | 4 threads | 8 threads |
|---|---|---|---|---|
| large_pyramid | 3,581 and 7,313 (0.48) | 2,391 and 4,129 (0.57) | 1,885 and 2,466 (0.61) | 1,026 and 1,634 (0.63) |
| many_pyramids | 10,869 and 24,558 (0.44) | 5,689 and 11,133 (0.46) | 4,220 and 8,254 (0.48) | 2,641 and 4,460 (0.54) |
| joint_grid | 8,864 and 10,879 (0.82) | 5,062 and 5,555 (0.87) | 3,288 and 3,593 (0.78) | 2,153 and 2,044 (0.83) |
| washer | 13,866 and 22,754 (0.55) | 7,514 and 13,508 (0.57) | 5,134 and 8,256 (0.65) | 4,063 and 5,002 (0.83) |
| mix | 8,523 and 13,496 (0.63) | 5,044 and 7,708 (0.65) | 2,731 and 4,179 (0.65) | 2,067 and 3,190 (0.65) |
| heights | 8,551 and 17,726 (0.49) | 5,861 and 11,869 (0.49) | 4,712 and 4,934 (0.87) | 2,442 and 3,383 (0.71) |
| mesh | 8,721 and 18,013 (0.51) | 5,253 and 10,089 (0.47) | 4,800 and 5,277 (0.78) | 2,133 and 2,827 (0.75) |
| sleep | 269 and 483 (0.49) | 145 and 282 (0.55) | 88.1 and 141 (0.60) | 63.9 and 105 (0.65) |

The time is the mean over all steps of a run: the median of 3 runs, and the fastest and slowest in
brackets. The ratio is the median of the ratios of neighbouring runs. p99 is the time that one step
in a hundred exceeds. "Boxes close" are pairs of shapes whose bounding boxes overlap, which are kept
to be tested. "Allocations" counts those of the second half of the steps; the 23 in the washer
come from lists that still grow there, and so do the single ones. A shape that touches a mesh in several
places counts as one touching pair.

## Version 0.4.0 against 0.3.0

µs per step, the median of 3 alternating rounds in the same noise; the change is the median of the
ratios of neighbouring runs. "Older processors" is the build with `BLOOD_CPU=x86-64`, which uses SSE2
only. With 0.3.0 it was timed once, in four scenes.

| scene | threads | 0.3.0 | 0.4.0 | change | older processors, 0.3.0 | 0.4.0 | older against AVX2 |
|---|---|---|---|---|---|---|---|
| 2D large_pyramid | 1 | 1,890 | 1,533 | -15 % | 11,974 | 1,908 | 1.24 |
| 2D large_pyramid | 8 | 725 | 680 | -6 % |  | 689 | 1.04 |
| 2D many_pyramids | 1 | 9,105 | 8,077 | -11 % |  | 10,548 | 1.36 |
| 2D many_pyramids | 8 | 3,082 | 2,285 | -20 % |  | 2,638 | 1.24 |
| 2D joint_grid | 1 | 4,870 | 4,924 | +1 % | 4,848 | 4,999 | 1.00 |
| 2D joint_grid | 8 | 1,398 | 1,400 | +0 % |  | 1,324 | 0.95 |
| 2D tumbler | 1 | 1,161 | 1,086 | -6 % |  | 1,170 | 1.08 |
| 2D tumbler | 8 | 739 | 721 | -3 % |  | 718 | 1.08 |
| 2D mix | 1 | 1,647 | 1,731 | +5 % | 7,373 | 1,957 | 1.12 |
| 2D mix | 8 | 808 | 687 | -15 % |  | 790 | 1.08 |
| 3D large_pyramid | 1 | 4,399 | 4,261 | +6 % | 42,865 | 4,366 | 1.11 |
| 3D large_pyramid | 8 | 1,080 | 1,000 | -8 % |  | 1,210 | 1.19 |
| 3D many_pyramids | 1 | 11,281 | 11,617 | +2 % |  | 11,828 | 1.02 |
| 3D many_pyramids | 8 | 2,722 | 2,703 | -3 % |  | 2,836 | 1.06 |
| 3D joint_grid | 1 | 8,416 | 8,453 | +0 % | 10,053 | 9,160 | 1.09 |
| 3D joint_grid | 8 | 2,195 | 2,122 | -3 % |  | 2,077 | 0.98 |
| 3D washer | 1 | 12,195 | 12,409 | -1 % |  | 13,488 | 1.09 |
| 3D washer | 8 | 4,136 | 3,658 | -4 % |  | 4,162 | 1.05 |
| 3D mix | 1 | 11,107 | 9,265 | -17 % | 53,247 | 9,130 | 1.04 |
| 3D mix | 8 | 2,196 | 2,222 | -3 % |  | 2,181 | 0.98 |
| 3D heights | 1 | 9,540 | 9,643 | -9 % | 59,060 | 10,107 | 1.10 |
| 3D heights | 8 | 3,525 | 2,582 | -22 % |  | 2,691 | 1.10 |
| 3D mesh | 1 | 9,400 | 8,819 | -6 % |  | 10,434 | 1.31 |
| 3D mesh | 8 | 2,746 | 2,082 | -24 % |  | 2,647 | 1.14 |

The solver no longer fuses multiplications and additions, which older processors can only do with a
function call for each number. In quieter runs that alone cost 1 to 3 % with AVX2; other changes, see
"What was tried", won back more. Two rows above show 5 and 6 % more time. Twice 12 further rounds of
both gave 1 and 3 % less for the large pyramid in 3D and 7 and 10 % less for the mix in 2D, so there it
was noise.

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
shape, and the centre of every body stays above the surface in all 600 steps. One capsule rolls over the
edge of the terrain here and not in Box3D, where it comes to rest in a valley before.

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
8 threads, the order swapped each round, at high priority and kept on the logical processors 0 to 15, the
fast cores. Other programs kept the PC busy, see the top.

Blood 0.0.23, `--release`, for its default processor x86-64-v3 (AVX2) unless stated. Box2D and Box3D: Clang from
Visual Studio 2026, `-O2 -DNDEBUG`. Box2D chooses its AVX2 solver itself; Box3D has SSE2 only. With more
than one thread both use their own scheduler, and these packages `std.tasks`.
Compiled for x86-64-v3 as well, Box3D was 1 to 6 % faster and Box2D the same or slower; `-O3` made
Box3D 6 to 10 % slower.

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
- **Fused multiply-add** saved 1 to 3 % of a step with AVX2, but each became eight function calls in a
  build for older processors, which then took up to 10 times as long. Doing the same exact rounding with
  SSE2 took 3 to 6 times as long in pyramids and mixes. Since 0.4.0 product and sum are rounded one after the
  other in every build, so all give the same bits.
- **Contacts in the order of their bodies:** each step sorts one of the 24 colours. On terrain and 8
  threads that saved about 20 %; pyramids are in order anyway.
- **Half rows:** the contact solver needs only the velocities when it writes. Loading and storing four
  numbers of a body instead of eight saved 4 to 6 % in 3D and 8 to 12 % in 2D. Joints in 2D got 10 %
  slower from it, since they read a whole row right after half of it was written, so they write all.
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
