# Blocks whose costly ones stand together

Problem: Share many small blocks among threads and add up the results, when some blocks cost much more than others.

Search words: load balance, static schedule, interleaved, omp

## Versions

- **A**: one range of neighbours for each thread
- **B** `pcsx2-293`: each thread takes every n-th block
- **C** `pcsx2-293`: the same with bands of 16 neighbours
- **D**: each thread takes one block of each group, at a place that changes from group to group
- **E** `ffmpeg-222`: a shared counter hands out 16 blocks at a time
- **F** `faiss-094`: a shared counter hands out shares that shrink towards the end
- **G** `highway-100`: each thread works through its own range, then helps in the ranges of the others
- **H** `eigen-119`: the costs are added up, and each thread gets a range of equal cost. Not if the cost of a block is not known before.

## Go straight to

- shape: all blocks cost the same: **A**. Gain over B 1.01-1.03x, C 1.07-1.34x, D 2.1-3.9x, E 1.09-1.61x, F 0.96-1.10x, G 0.99-1.06x, H 1.16-1.21x.
- shape: the cost rises along the list: **B** (`pcsx2-293`). Gain over A 2.0x, C 1.04-1.06x, D 1.26-1.64x, E 1.05-1.09x, F 0.99-1.02x, G 1.04-1.09x, H 1.08-1.10x.
- shape: a tenth of the blocks, side by side, costs far more, or only these have work: **B** (`pcsx2-293`). Gain over A 2.5-3.9x, C 0.99-1.13x, D 1.17-2.1x, E 1.10-3.1x, F 1.20-1.97x, G 1.01-1.29x, H 1.14-2.7x.
- shape: every sixth block is dear, and there are six threads: **A**. Gain over B 5.0-5.2x, C 1.15-1.16x, D 1.38-1.56x, E 1.06-1.10x, F 0.99-1.04x, G 1.00-1.01x, H 1.03-1.04x.
- Anything else: **G** (`highway-100`), the best over all measured cases without special needs. Gain over A 0.95-3.8x.

## Notes

- See the path `rows-of-uneven-length-in-threads` if the cost of a row is the number of its items.
- See the path `rows-of-a-triangle-in-threads` if each row is longer than the one before by a fixed amount.
- See the path `one-job-on-unequal-devices` if the workers differ in speed.
- B is right as long as dear blocks do not come at the distance of the thread count: then one thread gets all of them.
- If every block writes its own output, neighbouring blocks of B lie in the same cache lines of different threads; take C.
