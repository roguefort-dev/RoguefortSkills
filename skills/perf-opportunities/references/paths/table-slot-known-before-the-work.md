# Table slot known before the work

Problem: In each step some work of 100 to 400 ns is done, then one slot of a large table is read whose number was known before the work.

Search words: cache miss, pointer chasing

## Versions

- **A**: no prefetch
- **B** `rocksdb-134`: the number of the slot is computed first and the slot prefetched, then the work is done
- **C** `rocksdb-134` + `ffmpeg-094`: a short formula that is wrong in 3 of 100 steps gives the slot to prefetch; the read uses the exact number
- **D** `rocksdb-134` + `haproxy-140`: the work decides between two slots, and both are prefetched
- **E** `ffmpeg-094`: the slot of the next step is guessed from the usual pattern, right in about 60 of 100 steps
- **F** `rocksdb-134` + `embree-034`: as B, with a prefetch for writing

## Go straight to

- size: a table of 16 MB or more: **B** (`rocksdb-134`). Gain over A 1.07-1.80x, C 1.00-1.02x, D 1.00x, E 1.02-1.24x, F 1.00x.
- size: a table that fits into the first caches (32 KB): **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00-1.02x, F 1.00-1.01x.
- Anything else: **B** (`rocksdb-134`), the best over all measured cases without special needs. Gain over A 1.00-1.80x.

## Notes

- See the path `lines-to-be-changed` if a whole list of places is known in advance.
- See the path `items-named-by-a-mask` if the places come from the set bits of a mask.
- The more work a step does, the smaller the share of the gain.
- A prefetch right before the read changed nothing.
- For B the exact number must be known before the work, for D that it is one of two.
