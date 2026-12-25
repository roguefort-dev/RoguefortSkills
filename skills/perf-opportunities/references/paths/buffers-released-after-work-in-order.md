# Buffers released after work in order

Problem: A worker finishes items in the order in which they came and tells the sender, which then releases the buffers.

Search words: completion queue, acknowledgement, spsc, credit

## Versions

- **A**: the worker writes an entry with the number of the buffer for each item into a shared ring
- **B** `aeron-029`: one entry for each batch that the worker took, "all up to here"; the sender walks through its own list of buffers
- **C** `aeron-032`: the sender marks every 32nd item and its last one, and the worker writes an entry only for marked items
- **D** `aeron-029`: no entries: the worker moves a shared counter once for each batch. Not if the worker is a device that can only write entries.
- **E** `aeron-032`: the counter moves only when a quarter of the ring is done, and at the end. Not if finished buffers must come back soon, or the ring has few places to spare. Not if the worker is a device that can only write entries.

## Go straight to

- use: hardly any work for an item; size: the sender puts in about 4 at a time: **E** (`aeron-032`). Gain over A 1.59-1.70x, B 1.35-1.42x, C 1.14-1.24x, D 1.24-1.32x.
  - If finished buffers must come back soon, or the ring has few places to spare: **C** (`aeron-032`). Gain over A 1.37-1.42x, B 1.14-1.19x, D 1.06-1.10x.
- use: hardly any work for an item; size: the sender puts in about 32 at a time: **D** (`aeron-029`). Gain over A 1.39-1.57x, B 1.05-1.22x, C 1.14-1.33x, E 0.99-1.11x.
  - If the worker is a device that can only write entries: **B** (`aeron-029`). Gain over A 1.28-1.38x, C 1.05-1.13x.
- use: about 11 ns of work or more for an item: **A**. Gain over B 0.93-1.01x, C 0.93-1.01x, D 0.93-1.00x, E 0.93-1.00x. Nearly nothing to gain.
- use: few confirmations count, because each is dear (fewest stores): **E** (`aeron-032`). Gain over A 75-267x, B 4.5-16x, C 2.3-8.3x, D 4.5-16x. Counted in a model, not timed.
  - If finished buffers must come back soon, or the ring has few places to spare: **C** (`aeron-032`). Gain over A 32x, B 1.93x, D 1.93x.
- use: buffers must come back as soon as possible (fewest items): **A**. Counted in a model, not timed.
- Anything else: **C** (`aeron-032`), the best over all measured cases without special needs. Gain over A 0.99-1.42x.

## Notes

- See the path `queue-between-two-threads` if the question is how the items themselves are handed over.
- See the path `entries-announced-to-a-device` for the way to a device, not back.
- If items can be finished out of order, only A is right: B to E need them in order, and a list at the sender of the buffers in the order in which it sent them.
- In C the sender must mark its last item before a pause, and in E the worker must move the counter when it finds nothing more to do, or the last buffers never come back.
- Both threads ran on two cores that share their last cache.
- Not exactly the same result: within the moment at which a buffer is released; the order is the same.
