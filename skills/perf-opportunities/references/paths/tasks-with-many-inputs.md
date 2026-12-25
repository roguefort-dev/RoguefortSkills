# Tasks with many inputs

Problem: Run tasks of which most need the results of dozens of others, on several threads.

Search words: task graph, dag, atomic counter, topological sort

## Versions

- **A**: one thread, in an order that respects the inputs
- **B** `ffmpeg-227`: a counter of missing inputs for each task, which each finished input lowers; one queue. Needs several free threads.
- **C** `ffmpeg-227`: the same, but the thread that makes a task ready runs it at once. Needs several free threads.
- **D** `csound-079`: a blocked task stands in the list of one unfinished input and moves on when that one ends. Needs several free threads.
- **E** `csound-079` + `ffmpeg-227`: the same, but the thread that makes a task ready runs it at once. Needs several free threads.
- **F**: tasks sorted into levels; all threads wait until a level is done. Needs several free threads.

## Go straight to

- shape: tasks of about the same length in layers, each needs the whole layer before: **F**. Gain over A 1.59-6.2x, B 1.17-6.8x, C 1.20-6.7x, D 1.29-13x, E 1.26-13x.
  - On one thread: **A**.

## Notes

- See the path `tasks-that-wait-for-others` if each task needs one or two others.
- See the path `task-graph-run-for-every-block` if the same graph runs again for every block of data and most tasks have one to three inputs.
- Levels win because a layer has to end anyway before the next can start. If the lengths differ much and a task needs only a few others, they wait for the slowest one.
- Not exactly the same result: within the order in which ready tasks run; each one starts after all its inputs.
