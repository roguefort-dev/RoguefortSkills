# Matrix transposed on a device

Problem: A compute kernel transposes a matrix; reading along rows and writing along columns makes one side jump through memory.

Search words: tile, shared memory, workgroup shape

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each lane copies one item; workgroups of 64 x 1 lanes
- **B** `fftw-029`: the same with workgroups of 8 x 8 lanes
- **C** `fftw-029`: the same with workgroups of 16 x 16 lanes
- **D** `fftw-029`: the same with workgroups of 32 x 32 lanes
- **E** `fftw-029`: a workgroup reads a tile of 8 x 8 into shared memory by rows, and after a barrier writes it by rows of the result
- **F** `fftw-029`: the same with tiles of 16 x 16
- **G** `fftw-029`: the same with tiles of 32 x 32
- **H** `fftw-029` + `ggmlvk-031`: tiles of 16 x 16, with one unused item after each row in shared memory
- **I** `fftw-029` + `ggmlvk-031`: tiles of 32 x 32, with one unused item after each row
- **J** `fftw-029` + `ggmlvk-031`: tiles of 32 x 32, with two unused items after each row
- **K** `fftw-029` + `ggmlvk-031`: tiles of 32 x 32, with four unused items after each row

## Go straight to

- size: items of 4 bytes; shape: both sides are a power of two: **I** (`fftw-029` + `ggmlvk-031`). Gain over A 16-22x, B 2.0-2.1x, C 3.9x, D 15-22x, E 2.1x, F 1.13-1.16x, G 1.13x, H 1.13x, J 1.00x, K 1.00x.
- size: items of 16 bytes; shape: both sides are a power of two: **G** (`fftw-029`). Gain over A 4.8-8.0x, B 1.05-1.63x, C 1.27-1.54x, D 3.8-5.3x, E 1.02-1.66x, F 1.06-1.10x, H 1.06-1.08x, I 0.98-0.99x, J 0.99x, K 0.99-1.00x.
- shape: sides such as 1,000 x 3,000: **F** (`fftw-029`). Gain over A 2.3-6.9x, B 1.01-1.49x, C 2.1x, D 3.7x, E 1.50x, G 1.44x, H 1.00x, I 1.01x, J 1.01x, K 1.02x.
- Anything else: **F** (`fftw-029`), the best over all measured cases without special needs. Gain over A 2.3-19x.

## Notes

- See the path `transpose-in-place` if a processor transposes a matrix in its own memory.
- See the path `transform-result-in-wrong-order` if the transposition belongs to a Fourier transform.
- See the path `columns-of-a-tile-in-shared-memory` if the question is only how the tile lies in shared memory.
- With items of 16 bytes a tile of 32 x 32 takes 16 KB of shared memory, and more with unused items. Ask the device how much it has.
