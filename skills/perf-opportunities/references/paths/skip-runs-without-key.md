# Skip runs without key

Problem: Look up a key in several sorted runs that never change, from the newest to the oldest.

Search words: lsm, bloom filter, one hash, sstable

## Versions

- **A**: a binary search in each run until the key is found
- **B** `pebble-081`: a Bloom filter in front of each run, with the bits of a key anywhere in it; the hash is computed once for all runs
- **C** `pebble-081` + `pebble-084`: the same, with all bits of a key in one line of 64 bytes
- **D** `pebble-081` + `tigerbeetle-067`: the same, with one bit in each of the eight 32-bit words of a block of 32 bytes, tested together
- **E** `pebble-081` + `pebble-082`: a binary fuse filter: three bytes are read, joined by XOR and compared with 8 bits of the hash

## Go straight to

- hits: the key is in no run or in the oldest: **D** (`pebble-081` + `tigerbeetle-067`). Gain over A 3.3-19x, B 1.74-6.3x, C 1.41-5.0x, E 1.33-2.1x.
- hits: the key is in the newest run: **A**. Gain over B 1.44-1.85x, C 1.35-1.70x, D 1.08-1.30x, E 1.26-1.49x.
- use: each needless search is a read from disk (lowest share): **E** (`pebble-081` + `pebble-082`). Gain over B 2.1x, C 2.9-3.1x, D 3.0-3.2x.
- Anything else: **D** (`pebble-081` + `tigerbeetle-067`), the best over all measured cases without special needs. Gain over A 0.77-19x. Slower than A in "8 runs of 1,000 keys, key in the newest" (compiled for plain x86-64).

## Notes

- See the path `membership-filter-probe` if only the filter itself is the question.
- See the path `one-key-against-many-filters` if there are many runs and most of the time goes into their filters.
- See the path `one-name-in-stacked-tables` if the look-up opens a merged list of all tables to find one name.
- The filters take about 10 bits for each key. Making them is not in the times.
- The filter of E needs all keys at once and much memory while it is made, and no key can be added later.
- Measured with 8 runs in memory, of 1,000 to 262,144 keys each.
- Making the filter of E never ends if a key, or the same 64-bit hash, is there twice: remove doubles first, and give up after some attempts.
