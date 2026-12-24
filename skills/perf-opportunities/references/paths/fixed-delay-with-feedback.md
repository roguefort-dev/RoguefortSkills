# Fixed delay with feedback

Problem: Echo: add to each sample a part of the output of d samples ago.

## Versions

- **A**: a ring; both places are found by a remainder for each sample
- **B**: a ring with a power of two of places; both places are found by a mask
- **C** `liquiddsp-037`: two places move on, are compared with the end and set back to 0
- **D** `liquiddsp-002`: a ring of exactly d places with one index: read, then written
- **E** `kfr-043`: the block is cut into runs up to the end of the ring; the loop inside a run has no wrap test
- **F**: the same, but no run is longer than the delay, so that the part read and the part written never overlap
- **G** `skia-123`: each output is stored twice, one ring length apart, so that the read never wraps. Takes more memory.

## Go straight to

- size: delays of a few samples: **D** (`liquiddsp-002`). Gain over A 1.91-2.1x, B 0.99-1.02x, C 1.05-1.08x, E 1.03-2.1x, F 1.12-2.0x, G 1.13-1.26x.
- size: delays about as long as a block of 64 or longer: **E** (`kfr-043`). Gain over A 5.8-8.3x, B 2.4-4.3x, C 2.6-4.3x, D 2.2-3.9x, F 1.02-3.0x, G 3.2-5.0x.
- size: long delays of many lines, together far larger than the caches: **D** (`liquiddsp-002`). Gain over A 1.79-2.6x, B 0.99-1.36x, C 1.18-1.37x, E 1.00-1.54x, F 1.01-1.65x, G 1.46-2.0x.
- Anything else: **E** (`kfr-043`), the best over all measured cases without special needs.

## Notes

- See the path `delay-of-a-few-or-many-samples` if there is no feedback.
- The ring must have at least d places, in F more than d. D cannot change its delay without a new ring.
- In E a run longer than the delay reads values that the same run wrote: do not tell the compiler that the two parts are separate.
- E can also run in the ring of D, with exactly d places: each place is read and then written, so a long delay touches half the memory. For long delays of many lines this was faster than D in a plain build and slower than D with AVX-512.
