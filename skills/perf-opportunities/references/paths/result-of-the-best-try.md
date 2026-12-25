# Result of the best try

Problem: Try several filters on a block, keep the result of the best one.

Search words: png, encoder

## Versions

- **A**: the best filter is applied once more at the end
- **B** `x264-028`: it is remembered which filter wrote the buffer last; the best one is applied again only if it was another one
- **C**: a try that is better than all before is copied to the result
- **D** `liquiddsp-051`: two buffers: the next try is written over the loser. Not if the result has to stand at a fixed place.
- **E**: a buffer for each try. Not if the result has to stand at a fixed place. Takes more memory.

## Go straight to

- size: 2 tries: **C**. Gain over A 1.20-1.35x, B 0.97-1.31x, D 0.93-0.99x, E 0.87-0.96x. Slower than E in "16 x 16, 2 tries, best anywhere: ns per block" (compiled with AVX-512).
- size: 4 or 8 tries: **C**. Gain over A 0.96-1.18x, B 0.90-1.17x, D 0.95-1.00x, E 0.84-0.99x. Slower than B in "16 x 16, 8 tries, best mostly last: ns per block" (compiled for plain x86-64), E in "16 x 16, 4 tries, best anywhere: ns per block" (compiled with AVX-512).
- size: 4 tries; use: the result has to stand at a fixed place, so D and E copy it at the end: **C**. Gain over A 1.05-1.19x, B 0.93-1.19x, D 0.96-1.02x, E 0.87-1.00x. Slower than E in "16 x 16, 4 tries, best anywhere, at a fixed place: ns per block" (compiled with AVX-512).
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.96-1.35x.

## Notes

- The gain is one use of the filter, so it shrinks with the number of tries and is large only for two or three of them.
- In D and E the caller has to be told in which buffer the result lies.
- The filters were quick here. The slower the filter, the less the copies of C count.
