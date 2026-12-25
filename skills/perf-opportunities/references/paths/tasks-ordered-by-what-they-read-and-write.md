# Tasks ordered by what they read and write

Problem: Each task names the things that it reads and writes; work out which tasks must wait for which, so that the others can run at the same time.

Search words: dependency graph, ecs, scheduler, conflict, access

## Versions

- **A**: each pair of tasks is compared, thing by thing
- **B** `bevy-127`: each pair of tasks is compared with sets of bits, one bit for each thing
- **C** `entt-070`: one pass over the tasks; a table over all things holds the last writer and the readers since then
- **D** `entt-070`: the same, with a hash table that holds only the things in use

## Go straight to

- size: about 20 tasks that use few of thousands of things: **D** (`entt-070`). Gain over A 1.09-1.22x, B 2.2-3.4x, C 2.1-2.6x.
- size: about 20 tasks and 40 things: **C** (`entt-070`). Gain over A 2.5-2.6x, B 1.26-1.31x, D 2.5x.
- size: 200 tasks and more: **C** (`entt-070`). Gain over A 15-132x, B 11-336x, D 1.21-1.94x.
- use: the plan is kept, and its size counts (fewest for each task): **C** (`entt-070`). Gain over A 1.00-43x, B 1.00-43x, D 1.00x.
- Anything else: **C** (`entt-070`), the best over all measured cases without special needs. Gain over A 0.42-132x. Slower than A in "20 tasks, 4,000 things, making the plan" (compiled for plain x86-64).

## Notes

- See the path `jobs-with-conflicts-in-threads` if the question is how the threads run jobs whose conflicts are known.
- All four give the same order. A and B store every pair that must not overlap, C and D only the direct ones.
- In a model with 8 workers all four plans ended at the same time. Without a plan the tasks run one after the other, which took longer in every case but was not a version of this problem.
- D was measured with a cheap hash of the number of a thing.
- The table of C covers all things and is cleared for each plan.
