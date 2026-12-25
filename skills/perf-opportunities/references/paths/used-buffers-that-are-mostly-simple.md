# Used buffers that are mostly simple

Problem: Give used buffers back to their pool in groups of 32, where a buffer that has a second owner, a next part or another pool needs more work.

Search words: mbuf, reference count, bulk free, free list, nic

## Versions

- **A**: the record of each buffer is read and tested
- **B**: the same, and the records of the next group are prefetched
- **C** `haproxy-034`: a mark for each group, made when its buffers were put into the queue, says whether one of them needs the test; if not, the 32 addresses are copied. Not if a buffer can get a second owner or a next part while it waits in the queue.
- **D** `highway-031`: the queue was told at set-up that such buffers never come; the 32 addresses are copied without a look. Not if any buffer can have a second owner, a next part or another pool.

## Go straight to

- hits: all buffers are simple: **D** (`highway-031`). Gain over A 1.68-2.0x, B 1.77-2.4x, C 0.94-1.07x.
  - If any buffer can have a second owner, a next part or another pool: **C** (`haproxy-034`). Gain over A 1.67-1.98x, B 1.74-2.2x.
    - If a buffer can get a second owner or a next part while it waits in the queue: **A**. Gain over B 1.03-1.19x.
- hits: about 1 buffer in 50 has a second owner: **C** (`haproxy-034`). Gain over A 1.23-1.31x, B 1.28-1.42x.
  - If a buffer can get a second owner or a next part while it waits in the queue: **A**. Gain over B 1.03-1.10x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The times hold the whole round of a buffer: taken, filled, queued and given back.
- In D a single buffer that breaks the promise goes back to the pool while somebody still uses it. Check the promise in a test build.
- In one of ten processes C gained nothing; in the others it was clearly faster than A.
- The more special buffers there are, the more groups contain one: with 1 in 50 it is already about every second group.
