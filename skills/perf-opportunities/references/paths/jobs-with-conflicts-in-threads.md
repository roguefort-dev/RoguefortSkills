# Jobs with conflicts in threads

Problem: Run a set of jobs on several threads again and again; two jobs that use the same resource, and one of them writes it, must not overlap.

Search words: dependency graph, scheduler, read-write, ecs

## Versions

- **A**: a scheduler thread compares the resources of each waiting job with those of all running ones. Needs several free threads.
- **B** `bevy-127`: a scheduler thread; the conflicts of each job were worked out in advance as a set of bits. Needs several free threads.
- **C** `bevy-115` + `bevy-127`: no scheduler thread; whoever finishes a job takes the lock and starts others. Needs several free threads.
- **D** `bevy-115` + `bevy-127` + `highway-104`: the same, and if only one job can start, the thread runs it itself. Needs several free threads.
- **E** `entt-070` + `ffx-031`: the order of conflicting jobs is fixed in advance; each job counts its unfinished predecessors, and the last one to finish starts it. Needs several free threads.
- **F** `jolt-073`: groups of jobs without conflicts, one group after the other. Needs several free threads.

## Go straight to

- use: jobs of less than a microsecond: **E** (`entt-070` + `ffx-031`). Gain over A 2.0-2.7x, B 0.98-1.59x, C 1.13-1.35x, D 1.08-1.38x, F 1.14-1.31x.
- use: jobs of a few microseconds or more: **A**. Gain over B 0.93-1.02x, C 0.93-1.05x, D 0.91-1.12x, E 0.86-1.06x, F 0.92-1.14x. Slower than E in "many conflicts, jobs of 2 us" (compiled with AVX-512).

## Notes

- See the path `tasks-ordered-by-what-they-read-and-write` if the question is how to find out which jobs exclude each other.
- See the path `pieces-of-work-on-several-threads` if the pieces are independent, or each one touches only its two neighbours.
- Resources that a job uses must be known before the start for every version but the first.
- Not exactly the same result: within the order of the jobs: conflicting ones never overlap, but which one goes first may differ.
