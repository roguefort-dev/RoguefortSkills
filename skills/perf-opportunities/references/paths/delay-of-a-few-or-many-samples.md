# Delay of a few or many samples

Problem: Delay a signal by D samples; D is at least 1 and stays the same.

Search words: ring buffer, circular buffer, modulo, wrap

## Versions

- **A**: the last D values lie in order of age and all move by one place for each sample
- **B**: the same, moved with one block copy for each sample
- **C**: the same for a length that the compiler knows, up to 8: a new array is made from the old one, so that the values stay in registers. Not if the length is only known at run time.
- **D**: ring of D + 1 places, the index is taken by the remainder of a division
- **E** `pcsx2-052`: ring with a power of two as size, the index is masked
- **F** `liquiddsp-037`: ring of D + 1 places, the index is compared with the end and set to zero
- **G** `liquiddsp-002`: ring of exactly D places: read the old value, write the new one there
- **H** `liquiddsp-023`: a long line in which the window only moves on; the last D values go back to its begin when the end is reached. Takes more memory.
- **I** `kfr-043`: ring of exactly D places; each block is cut where the ring ends, and the inner loop has no test
- **J** `skia-123`: ring of D places, and each sample is written twice, D places apart. Takes more memory.

## Go straight to

- size: delay of 1 to 8, blocks of up to 64 samples: **C**. Gain over A 1.47-19x, B 3.5-19x, D 3.6-10x, E 1.11-2.2x, F 1.13-2.3x, G 1.27-3.1x, H 0.57-2.1x, I 0.84-6.6x, J 1.30-3.6x. Slower than H in "delay of 2, blocks of 64" (compiled for plain x86-64), I in "delay of 8, blocks of 16" (compiled for plain x86-64).
  - If the length is only known at run time: **H** (`liquiddsp-023`). Gain over A 0.81-23x, B 2.9-24x, D 2.2-12x, E 0.95-2.4x, F 0.92-2.7x, G 0.94-3.3x, I 0.87-5.8x, J 1.11-3.7x. Slower than A in "delay of 1, blocks of 16" (compiled with AVX-512), I in "delay of 8, blocks of 16" (compiled for plain x86-64).
    - If memory is tight: **E** (`pcsx2-052`). Gain over A 0.85-9.6x, B 3.0-9.8x, D 2.3-5.1x, F 0.96-1.12x, G 0.98-1.41x, I 0.57-3.1x. Slower than A in "delay of 1, blocks of 16" (compiled with AVX-512), I in "delay of 8, blocks of 64" (compiled for plain x86-64).
- size: delay of about 20, blocks of up to 64 samples: **I** (`kfr-043`). Gain over A 11-24x, B 11-24x, D 3.7-9.6x, E 1.40-2.3x, F 1.44-2.4x, G 1.56-3.2x, H 0.79-1.11x, J 1.67-3.7x. Slower than H in "delay of 20, blocks of 64" (compiled for plain x86-64).
- size: delay of hundreds of samples or more: **I** (`kfr-043`). Gain over A 69-13624x, B 69-13557x, D 3.2-17x, E 1.55-3.9x, F 1.48-4.0x, G 1.56-5.7x, H 0.99-1.39x, J 1.79-6.6x.
- size: delay of 1 to 20, blocks of about 1,000 samples: **H** (`liquiddsp-023`). Gain over A 3.2-40x, B 14-40x, C 1.72-2.7x, D 13-19x, E 3.2-3.8x, F 3.7-4.0x, G 4.8-5.5x, I 1.36-12x, J 5.1-6.4x.
  - If memory is tight: **E** (`pcsx2-052`). Gain over A 1.00-11x, B 4.2-11x, C 0.54-0.81x, D 3.5-5.5x, F 1.01-1.16x, G 1.45-1.49x, I 0.37-3.1x. Slower than C in "delay of 1, blocks of 1024" (compiled for plain x86-64), I in "delay of 20, blocks of 1024" (compiled with AVX-512).
- Anything else: **I** (`kfr-043`), the best over all measured cases without special needs. Gain over A 0.31-13624x. Slower than A in "delay of 1, blocks of 64" (compiled with AVX-512).

## Notes

- See the path `fixed-delay-with-feedback` if the output is fed back.
- The ring with a mask takes up to twice the memory of D values.
- In the ring with the remainder (D) keep the remainder as the next index: an index that only grows gives a wrong place when it wraps around.
- Look at the machine code of C: if the values are shifted in place, the compiler makes a block copy in memory of it, which is as slow as A.
- H and J keep the last D samples in one straight piece, for code that reads them all; the rings do not.
