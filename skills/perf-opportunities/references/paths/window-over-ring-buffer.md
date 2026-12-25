# Window over ring buffer

Problem: A weighted sum over the latest samples in a ring buffer.

Search words: fir, delay line, double buffer, wrap

## Versions

- **A**: the index modulo the size at every step
- **B** `liquiddsp-037`: the index goes up by one and is set to zero at the end
- **C** `haproxy-095`: the size is subtracted at the end by a mask made from a sign, no branch
- **D**: the size is rounded up to a power of two and the index masked. Not if the size of the ring is fixed and not a power of two.
- **E** `brotli-043`: one test before the loop: a window that does not wrap is read straight, else as B
- **F** `fftw-016`: two straight loops, one up to the end of the ring and one from its start
- **G** `skia-123` + `fftw-016`: each sample is written twice, at p and at p + size, so that every window is straight. Takes more memory.

## Go straight to

- size: a window much shorter than the ring, up to 64 samples: **E** (`brotli-043`). Gain over A 1.81-8.6x, B 1.14-5.2x, C 1.23-5.2x, D 0.87-2.5x, F 0.94-1.25x, G 0.92-1.16x. Slower than D in "ring of 200, window of 16" (compiled for plain x86-64).
- size: a window as long as the ring: **F** (`fftw-016`). Gain over A 6.7-29x, B 4.0-19x, C 4.0-14x, D 2.0-6.0x, E 4.0-19x, G 0.82-1.16x. Slower than G in "ring of 200, window of 200" (compiled with AVX-512).
- Anything else: **F** (`fftw-016`), the best over all measured cases without special needs. Gain over A 1.53-29x.

## Notes

- The window must not be longer than the ring.
- Not exactly the same result: within rounding for floats, because F adds two parts and a straight loop may be turned into vectors; the same for whole numbers.
