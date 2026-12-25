# Repeats counted in one scan

Problem: Many counters wait for the same byte that ends a run, each with its own start and its own bounds; report every place where a count lies within them.

Search words: regex, bounded repeat, memchr

## Versions

- **A**: each counter tests every byte for itself
- **B**: each counter searches the end of the run for itself, 16 bytes at a time
- **C**: one scan for all counters, byte by byte
- **D** `vectorscan-018`: one scan for all counters, 16 bytes at a time; then each counter works out its reports from the one end

## Go straight to

- size: any: **D** (`vectorscan-018`). Gain over A 10-705x, B 1.38-31x, C 1.10-8.8x.

## Notes

- See the path `runs-counted-with-a-byte-each` if every counter is ended by a byte of its own.
- All counters have to wait for the same class of bytes. If each has its own, see the other page.
