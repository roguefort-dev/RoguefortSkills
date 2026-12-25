# Three steps over a picture

Problem: Send a picture through three steps in a row (blur of 3 x 3, sharpen, tone curve), each of which needs the rows around a pixel.

Search words: stencil, line buffer, overlapped tiling, halide

## Versions

- **A**: each step runs over the whole picture; the row is looked up for every sample
- **B** `nginx-092`: the same, with the pointers to the rows taken before the loop over a row
- **C**: each step runs over the whole picture, with a loop over a row that the compiler puts into lanes
- **D** `dav1d-061`: the steps follow each other row by row; the rows between them lie in a ring of four
- **E** `dav1d-061` + `jpegturbo-065`: the same with three rows, whose pointers change places
- **F** `ffmpeg-090` + `libvips-019`: a strip of 16 rows goes through one step, then the rows that are ready go through the next
- **G** `ffmpeg-090`: strips of 16 rows go through all steps on their own; each computes its margin again
- **H** `jolt-052`: tiles of 128 x 64 go through all steps on their own, each with a margin on all sides
- **I** `ffmpeg-186`: each step works in place and saves only the one old row that it still needs

## Go straight to

- size: up to 1920 x 1080: **D** (`dav1d-061`). Gain over A 2.7-5.9x, B 2.2-4.7x, C 0.99-1.03x, E 1.00x, F 1.01-1.03x, G 1.06-1.11x, H 1.11-1.46x, I 1.13-1.43x.
- size: 8000 x 1000: **D** (`dav1d-061`). Gain over A 2.9-6.0x, B 2.3-4.8x, C 1.01-1.11x, E 0.99-1.00x, F 1.00-1.03x, G 1.06-1.08x, H 1.38-1.97x, I 1.22-1.65x.
- use: the memory between the steps counts (fewest samples): **I** (`ffmpeg-186`). Gain over A 43-360x, B 43-360x, C 43-360x, D 1.33x, E 1.00x, F 43-360x, G 6.0x, H 0.75-24x. Slower than H in "8000 x 1000: samples kept between the steps" (compiled for plain x86-64).
- Anything else: **D** (`dav1d-061`), the best over all measured cases without special needs. Gain over A 2.7-6.0x.

## Notes

- See the path `sums-of-three-by-three-pixels` if the sum of 3 x 3 pixels is the only step.
- The loops over a row were written plainly and put into lanes by the compiler.
- Strips and tiles that compute their margin again do not depend on each other, so threads could share them. Only one thread was timed.
- E keeps as few rows between the steps as I, and it was faster, so take E if a second picture for the result is there.
- The time of I includes a copy of the input, because the measurement needs it again.
- Up to 1920 x 1080 the time of D was that of C; what it saves there is memory. With 8000 x 1000 it was faster in the build with wide lanes, and equal in the other.
