# Spare room of several heaps

Problem: Several garbage-collected heaps, or caches with clean-ups, share the memory of one machine.

Search words: memory limit, heap size, balancer

## Versions

- **A**: each heap may grow by a fixed share of its live data
- **B**: the same room for each heap
- **C** `v8-173`: room by the square root of live size times speed of allocation
- **D** `v8-173`: the same without the speed
- **E** `caffeine-002`: room moves to the heap where it gains most

## Go straight to

- size: any: **C** (`v8-173`). Gain over A 1.86-17x, B 0.97-2.6x, D 1.28-2.6x, E 1.23-3.2x.

## Notes

- These are times of a model, not of a real collector.
- The highest amount of memory in use differs between the versions, also when the average is the same.
- Not exactly the same result: within the split of the memory: all versions use the same amount on average, but give each heap another share.
