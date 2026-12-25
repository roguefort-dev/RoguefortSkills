# Barriers between jobs on different buffers

Problem: Many dispatches are recorded, each reads two ranges of memory and writes one, and most of them do not depend on the one before.

Search words: pipeline barrier, hazard tracking, compute graph, vulkan

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a barrier for all memory behind each dispatch
- **B**: a barrier behind each dispatch that names only the range written before it
- **C** `ggmlvk-056`: a barrier only if the ranges of the next dispatch overlap with a range used since the last barrier; it names what was written since then
- **D** `ggmlvk-056`: the last access is kept with each buffer; a barrier for a single buffer when its next use collides
- **E** `ggmlvk-056`: as C, but up to 20 dispatches that must wait are skipped, and later ones that touch nothing of them are taken forward
- **F** `bevy-128`: each dispatch gets a depth, the most barriers on any way to it; the dispatches are sorted by depth, with one barrier between two depths that names the ranges written
- **G** `bevy-128`: the same with a barrier for all memory between two depths

## Go straight to

- shape: one chain, each dispatch needs the one before: **D** (`ggmlvk-056`). Gain over A 1.34x, B 1.01x, C 1.00x, E 1.01x, F 1.00x, G 1.34x.
- shape: 8 independent chains, recorded chain after chain: **F** (`bevy-128`). Gain over A 3.7x, B 2.8x, C 2.8x, D 2.8x, E 1.82x.
- shape: 64 independent chains, recorded chain after chain; size: 4 KB for each dispatch: **F** (`bevy-128`). Gain over A 4.9x, B 3.6x, C 3.0x, D 3.0x, E 1.19x, G 1.02x.
- shape: 64 independent chains, recorded chain after chain; size: 1 MB for each dispatch: **E** (`ggmlvk-056`). Gain over A 1.70x, B 1.22x, C 1.15x, D 1.15x, F 1.00x, G 1.01x.
- shape: a net, where each dispatch needs results of two of the 40 before it: **E** (`ggmlvk-056`). Gain over A 3.8x, B 1.19-2.9x, C 1.02-1.18x, D 1.12-2.2x, F 1.00-1.01x, G 1.07x.
- Anything else: **F** (`bevy-128`), the best over all measured cases without special needs. Gain over A 1.34-4.9x.

## Notes

- See the path `time-of-single-dispatches-on-the-device` if the question is which dispatch takes the time.
- If dispatches that do not depend on each other already stand side by side in the list, C is enough: it keeps the order and was as fast there. E to G pay if chains were recorded one after the other.
- E to G change the order of the dispatches. Every access must be declared, also to scratch memory: one that is missing gives wrong results only now and then.
- Commands can be recorded once and used often. If they are recorded anew each time, the search for overlaps costs time on the processor, most of all when many dispatches stand between two barriers.
