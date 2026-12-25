# Fixed delay with feedback

Problem: Echo: add to each sample a part of the output of d samples ago.

Search words: comb filter, delay line, ring buffer, reverb

## Versions

- **A**: a ring; both places are found by a remainder for each sample
- **B**: a ring with a power of two of places; both places are found by a mask
- **C** `liquiddsp-037`: two places move on, are compared with the end and set back to 0
- **D** `liquiddsp-002`: a ring of exactly d places with one index: read, then written
- **E** `kfr-043`: the block is cut into runs up to the end of the ring; the loop inside a run has no wrap test
- **F** `kfr-043`: the same, but no run is longer than the delay, so that the part read and the part written never overlap
- **G** `skia-123`: each output is stored twice, one ring length apart, so that the read never wraps. Takes more memory.
- **H** `kfr-043` + `liquiddsp-002`: a ring of exactly d places, cut into runs up to its end; in a run each place is read and then written

## Go straight to

- size: delays of a few samples: **D** (`liquiddsp-002`). Gain over A 1.89-2.1x, B 0.99-1.02x, C 1.03-1.08x, E 1.02-2.1x, F 1.15-2.0x, G 1.13-1.27x, H 1.00-1.14x.
- size: delays about as long as a block of 64 or longer: **E** (`kfr-043`). Gain over A 5.9-9.4x, B 2.5-4.0x, C 2.7-4.2x, D 2.2-3.9x, F 1.03-3.2x, G 3.2-5.1x, H 0.94-1.25x.
- size: long delays of many lines, together far larger than the caches: **H** (`kfr-043` + `liquiddsp-002`). Gain over A 3.1-3.5x, B 1.53-1.91x, C 1.52-2.4x, D 1.14-1.95x, E 1.84-1.92x, F 1.84-1.91x, G 2.4-2.9x.
- Anything else: **H** (`kfr-043` + `liquiddsp-002`), the best over all measured cases without special needs. Gain over A 1.69-8.3x.

## Notes

- See the path `delay-of-a-few-or-many-samples` if there is no feedback.
- See the path `many-delay-lines-with-feedback` if each new value depends on the outputs of several lines.
- See the path `taps-of-a-signal-delayed-twice` if nothing is fed back, and several outputs read the same delayed signal.
- The ring must have at least d places, in F more than d. D and H cannot change their delay without a new ring.
- In E a run longer than the delay reads values that the same run wrote: do not tell the compiler that the two parts are separate.
- The ring of exactly d places touches the least memory, which counts for long delays of many lines.
