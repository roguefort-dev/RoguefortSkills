# Many delay lines with feedback

Problem: Read and write many delay lines of different lengths for every sample; each new value depends on the outputs of all lines.

Search words: reverb, ring buffer, interleave, circular buffer

## Versions

- **A**: each line has a place of its own, wrapped by a remainder
- **B** `liquiddsp-037`: each line has a place of its own, set to zero when it reaches the end
- **C** `faust-061`: sizes are rounded up to powers of two; one counter for all lines, wrapped by a mask
- **D** `faust-061`: one counter, and all rings have the size of the largest. Takes more memory.
- **E** `faust-061`: one counter, rings of one size, and the cells of the same moment lie side by side. Takes more memory. Needs a storage order of its own.
- **F** `ffmpeg-025`: the samples up to the next end of any line run without a test

## Go straight to

- size: any: **E** (`faust-061`). Gain over A 1.21-1.59x, B 1.11-1.41x, C 1.11-3.8x, D 0.96-1.27x, F 0.94-1.52x.
  - If memory is tight: **F** (`ffmpeg-025`). Gain over A 0.94-1.48x, B 0.87-1.31x, C 0.78-3.8x. Slower than B in "64 lines, delays 20 to 500" (compiled for plain x86-64), C in "64 lines, delays 20 to 500" (compiled for plain x86-64).

## Notes

- See the path `rings-of-one-size-written-in-step` if all rings have the same size, a power of two.
- See the path `fixed-delay-with-feedback` if each line feeds back only into itself.
