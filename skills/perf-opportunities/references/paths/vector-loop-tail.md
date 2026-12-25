# Vector loop tail

Problem: A loop with vectors over numbers of 32 bits leaves some items at the end that do not fill a vector.

Search words: masked load, overlapping, remainder, avx-512, scalar loop

## Versions

- **A**: a loop with one item at a time for the rest
- **B** `opus-094`: a vector of half the width, then a quarter, then single items
- **C** `ffmpeg-171`: input and output are the same list: the vector that ends at the last item is computed first and stored last. Needs AVX-512. Not if the operation may not be done twice on the same item.
- **D** `ffmpeg-171`: the last vector is moved back so that it ends at the last item; it does some items a second time. Not if the operation may not be done twice on the same item.
- **E** `cmsisdsp-009`: full vectors; the last step works with a mask of the lanes in use. Needs AVX-512.
- **F** `volk-051`: every step has a mask for its lanes, so one loop does all. Needs AVX-512.
- **G** `cmsisdsp-025`: full vectors, then one step whose loads and stores have a mask. Needs AVX2.
- **H** `cmsisdsp-025`: the rest is copied into a cleared list of one vector, computed at full width and copied out

## Go straight to

- shape: the list is changed in place, the same length in every call; size: up to about 25 items, no multiple of the vector, vectors of 16: **E** (`cmsisdsp-009`). Gain over A 1.08-1.85x, B 1.00-1.44x, C 0.90-1.16x, F 0.90-1.19x. Slower than F in "23 numbers" (compiled with AVX-512).
  - On a processor without AVX-512: **B** (`opus-094`). Gain over A 1.09-1.79x.
- shape: into another list, the same length in every call; size: 3 or 8 items, vectors of 8: **A**. Gain over B 1.00-1.60x, D 1.00-1.42x, G 1.00-2.5x, H 1.79-6.3x.
- shape: into another list, the same length in every call; size: 15 to 1,000 items, vectors of 8: **D** (`ffmpeg-171`). Gain over A 1.18-1.53x, B 1.09-1.63x, G 1.01-1.83x, H 1.28-4.5x.
  - If the operation may not be done twice on the same item: **A**. Gain over B 0.80-1.35x, G 0.74-1.45x, H 0.84-3.6x. Slower than B in "squares, 15 numbers" (compiled with AVX-512), G in "squares, 15 numbers" (compiled with AVX-512), H in "squares, 1001 numbers" (compiled for plain x86-64).
- shape: into another list, another length in every call; size: up to 16 items, vectors of 8: **G** (`cmsisdsp-025`). Gain over A 2.3-2.8x, B 2.5-3.4x, D 0.97-1.32x, H 2.6-3.5x.
  - On a processor without AVX2: **D** (`ffmpeg-171`). Gain over A 2.4x, B 2.6x, H 2.7x.
    - If the operation may not be done twice on the same item: **A**. Gain over B 1.08x, H 1.13x.
- shape: the list is changed in place, the same length in every call; size: 100 items or more, vectors of 16:
  - Compiled for plain x86-64: **B** (`opus-094`). Gain over A 1.00-1.30x, C 1.00-1.21x, E 1.00-1.07x, F 1.31-1.90x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 0.91-1.00x, C 0.97-1.05x, E 0.93-1.00x, F 1.15-1.71x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `last-bytes-of-a-vector-loop` if the items are bytes.
- See the path `filter-length-that-fills-no-vector` if you choose the length of the list yourself.
- In place the vectors had 16 lanes in every version, also in the plain build. Into another list they had 8.
- The vector that is moved back needs a list of at least one vector. Shorter lists went through the mask or the loop for single items.
- From about 1,000 numbers on the rest in place hardly mattered; only a mask in every step cost time.
- The lists changed in place took turns, so that no call read what the call before had just stored. If the same short list is changed again and again, compare anew.
- Into another list, with another length of 9 to 40 items in every call: the last vector moved back was ahead when compiled for plain x86-64, the step with a mask with AVX-512 allowed. Both were far ahead of all other versions.
