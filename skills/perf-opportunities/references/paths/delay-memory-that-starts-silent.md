# Delay memory that starts silent

Problem: Start a delay line in memory that was used before; reads before the first full round must give silence.

Search words: zeroing, memset, echo, valid length

## Versions

- **A**: the whole memory is cleared when the line is made
- **B** `supercollider-016`: nothing is cleared: until the line is full, a read of a place that was never written gives zero
- **C** `aeron-033`: each block clears a piece of the line from its end backwards, faster than the writer moves; reads test nothing. Not if the delay can be long right after the start.
- **D** `jemalloc-126` + `jemalloc-125`: fresh pages of the system, which are zero, for each line, given back at the end

## Go straight to

- use: many lines are made, or notes are short: **B** (`supercollider-016`). Gain over A 1.21-43834x, C 0.98-3.0x, D 1.05-12052x.
- use: lines that run for a long time after they are full: **A**. Gain over B 0.99-1.02x, C 1.02-1.07x. Nothing to gain: the versions are close together.
- Anything else: **B** (`supercollider-016`), the best over all measured cases without special needs. Gain over A 0.98-43834x.

## Notes

- B and C need a delay of at least one sample, or a write before the read.
- In B switch to the reads without a test once the line is full.
