# Transform a little too long for shared memory

Problem: The 8,192 or 16,384 points of a Fourier transform fit into the registers of a workgroup, but not into its 32 KB of shared memory.

Search words: fft, vulkan, local memory, register window

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A** `vkfft-001` + `fftw-027`: two passes over device memory; a workgroup takes 8 neighbouring columns through shared memory
- **B** `vkfft-001` + `fftw-027`: the same with 16 columns
- **C** `vkfft-001` + `fftw-027`: the same with 32 columns
- **D** `vkfft-001` + `fftw-027`: 16 columns, but in the first pass neighbouring lanes write points of different columns
- **E** `vkfft-001` + `fftw-027`: 32 columns, neighbouring lanes as in D
- **F** `vkfft-031`: one pass, the points stay in registers; in each round every lane shows some of its registers in shared memory, and the reader tests whether its value is there. Not if the device allows no workgroup of 512 or 1,024 lanes.
- **G** `vkfft-031`: one pass; each round is for one range of places, and the writer tests whether its value belongs there. Not if the device allows no workgroup of 512 or 1,024 lanes.
- **H** `vkfft-031`: one pass; all real parts go through shared memory, then all imaginary parts, without any test. Not if the device allows no workgroup of 512 or 1,024 lanes.

## Go straight to

- size: 8,192 points: **H** (`vkfft-031`). Gain over A 1.94-2.7x, B 1.58-2.0x, C 1.73-1.99x, D 2.0-2.1x, E 3.2-4.8x, F 1.05-1.72x, G 1.02-1.52x.
  - If the device allows no workgroup of 512 or 1,024 lanes: **B** (`vkfft-001` + `fftw-027`). Gain over A 0.97-1.70x, C 0.99-1.10x, D 1.02-1.32x, E 1.57-3.0x.
- size: 16,384 points, 32 MB in all: **B** (`vkfft-001` + `fftw-027`). Gain over A 1.56x, C 1.10x, D 1.28x, E 3.0x, F 2.7x, G 2.3x.
- size: 16,384 points, 256 MB in all: **G** (`vkfft-031`). Gain over A 1.16x, B 1.18x, C 1.19x, D 1.23x, E 2.0x, F 1.04x.
  - If the device allows no workgroup of 512 or 1,024 lanes: **A** (`vkfft-001` + `fftw-027`). Gain over B 1.02x, C 1.03x, D 1.06x, E 1.76x.
- Anything else: **B** (`vkfft-001` + `fftw-027`), the best over all measured cases without special needs. Gain over A 0.97-1.70x.

## Notes

- See the path `transform-inside-a-workgroup` if all points fit into shared memory.
- See the path `transform-longer-than-shared-memory` if the points do not even fit into the registers of a workgroup.
- H needs shared memory for one part (4 bytes) of every point, so it ends at 8,192 points with 32 KB.
- A to E write to a buffer of the size of the data between the two passes.
- Not exactly the same result: within rounding.
