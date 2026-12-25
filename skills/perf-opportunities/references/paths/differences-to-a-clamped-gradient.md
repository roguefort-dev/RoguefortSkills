# Differences to a clamped gradient

Problem: Replace each 16-bit sample of a picture by its difference to left + upper - corner, limited to the range between left and upper.

Search words: predictor, median

## Versions

- **A**: tests for the edges of the picture at each sample, sums in 32 bits
- **B** `dav1d-025`: first sample apart, then a loop without edge tests; sums in 32 bits, vectors made by the compiler. Needs AVX2.
- **C** `dav1d-025` + `libjxl-047`: the same loop; the corner is compared with the smaller and the larger neighbour to choose the result, so 16-bit sums may wrap. Needs AVX2.
- **D** `snes9x-158` + `libjxl-047`: both rows are copied to a line with one more place in front, then the same loop from the first sample on. Needs AVX2.
- **E** `dav1d-025`: no edge tests, 32-bit sums in vectors written by hand. Needs AVX2.
- **F** `dav1d-025` + `highway-044`: the same, the middle of three values by XOR with their minimum and maximum. Needs AVX2.
- **G** `dav1d-025` + `libjxl-047`: the choice by comparing the corner, in 16-bit lanes written by hand. Needs AVX2.
- **H** `ffmpeg-161` + `libjxl-047`: the picture is kept with a border and room for whole vectors, so that one loop of 16-bit lanes runs over the row; only its first sample is corrected afterwards. Needs a storage order of its own. Needs AVX2.

## Go straight to

- size: rows of up to about 100 samples: **H** (`ffmpeg-161` + `libjxl-047`). Gain over A 1.54-7.2x, B 1.44-3.0x, C 1.49-2.8x, D 2.3-3.2x, E 1.20-1.66x, F 1.35-2.1x, G 1.00-1.43x.
  - If the storage order is given: **G** (`dav1d-025` + `libjxl-047`). Gain over A 1.31-5.0x, B 1.22-2.2x, C 1.24-2.8x, D 1.88-3.1x, E 0.90-1.41x, F 0.95-1.75x. Slower than E in "24 x 4096, smooth: ns per sample" (compiled with AVX-512).
    - On a processor without AVX2: **A**.
- size: rows of about 2,000 samples: **H** (`ffmpeg-161` + `libjxl-047`). Gain over A 2.2-8.0x, B 1.93-2.2x, C 1.17-1.22x, D 1.70-1.95x, E 1.90-2.1x, F 2.3-2.8x, G 1.03-1.16x.
  - If the storage order is given: **G** (`dav1d-025` + `libjxl-047`). Gain over A 1.94-7.0x, B 1.72-1.93x, C 1.04-1.16x, D 1.57-1.73x, E 1.77-1.85x, F 2.1-2.4x.
    - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `row-filter-with-mirrored-ends` if a row is filtered with weights and its ends are mirrored.
- B, C and D are plain loops and also work without AVX2; they were only measured with it.
- H reads and writes up to a full vector behind each row: give picture and output that room.
- All versions use the same rule at the edges: above the first row stands 0, and left of the first column the sample above. Another rule changes the first row and the first sample of each row.
