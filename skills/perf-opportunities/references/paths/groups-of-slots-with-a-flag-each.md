# Groups of slots with a flag each

Problem: A writer fills slots of a ring in groups, and one reader takes them in order; how does it learn that a slot is ready?

Search words: spsc, release store, sequence number

## Versions

- **A**: the flag of each slot is set as soon as its data is there
- **B** `aeron-090`: all slots are written with their flags, and the flag of the first slot of the group is set last
- **C**: all data of the group is written first, then all flags in order
- **D** `aeron-029` + `seastar-106`: no flags: one shared counter is moved once for each group. Not if the slots must each have a flag, for example because a device or other readers use them.
- **E** `aeron-090`: only the first slot of a group has a flag, and the size of the group stands beside it. Not if the slots must each have a flag, for example because a device or other readers use them.

## Go straight to

- rate: hardly any work between two slots; size: ring of 256 slots: **A**. Gain over B 1.00-1.05x, C 1.00-1.01x, D 1.01-1.09x, E 1.02-1.22x.
- rate: hardly any work between two slots; size: ring of 4,096 slots, groups of 4: **A**. Gain over B 1.02-1.05x, C 1.04-1.05x, D 1.97-2.1x, E 0.99-1.18x.
- rate: hardly any work between two slots; size: ring of 4,096 slots, groups of up to 32: **E** (`aeron-090`). Gain over A 1.10-1.47x, B 1.27-1.51x, C 1.90-2.6x, D 0.91-1.07x.
  - If the slots must each have a flag, for example because a device or other readers use them: **A**. Gain over B 0.88-1.25x, C 1.61-1.92x. Slower than B in "groups of 32, ring of 4096, no work between slots" (compiled with AVX-512).
- rate: a little work between two slots (two multiplications or more): **A**. Gain over B 1.00-1.05x, C 1.00-1.38x, D 0.99-1.33x, E 0.99-1.03x. Mostly nothing to gain.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `queue-between-two-threads` if the kind of ring is still open and items are handed over one by one.
- See the path `marks-of-a-group-made-visible` if the writer must look at a flag of another thread after its marks.
- B and E are right only if the reader takes the slots strictly in order and never looks at a later one first.
- A flag is the position plus one, so nobody has to clear it. In E a slot can keep an old flag for many rounds, so the position in it should be too wide to wrap (64 bits). With a flag that is only 0 or 1 the reader must clear it.
- Both threads ran on two cores that share their last cache; slots of 16 bytes.
- Not exactly the same result: within the moment at which a slot can be seen.
