# Barriers planned by the host

Problem: Before thousands of dispatches are recorded, the host works out where barriers have to stand. The time is that of the host for one plan.

Search words: hazard tracking, compute graph, command recording, vulkan

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A** `ggmlvk-056`: the ranges of each dispatch are compared with all ranges used since the last barrier
- **B** `ggmlvk-056`: the last access is kept with each buffer, and only the buffers of the dispatch are looked at
- **C** `ggmlvk-056`: as A, but up to 20 dispatches that must wait are skipped, and later ones that touch nothing of them are taken forward
- **D** `bevy-128`: each dispatch gets a depth from those whose results it reads; then the dispatches are sorted by depth

## Go straight to

- shape: at most a few dozen dispatches between two barriers: **A** (`ggmlvk-056`). Gain over B 3.3-9.5x, C 18-557x, D 0.99-2.8x.
- shape: about a thousand dispatches between two barriers: **D** (`bevy-128`). Gain over A 164x, B 7.6x, C 199x.
- Anything else: **D** (`bevy-128`), the best over all measured cases without special needs. Gain over A 0.35-164x. Slower than A in "planning 4096 jobs, 16 chains, chain after chain".

## Notes

- See the path `barriers-between-jobs-on-different-buffers` if the time on the device is the question, which usually weighs more.
- A barrier behind each dispatch needs no plan at all, but on the device it was the slowest form.
- A plan that is kept with the recorded commands is paid once.
- Not exactly the same result: within where the barriers stand: the plans differ, and so does the time on the device; all give right results.
