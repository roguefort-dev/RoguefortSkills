# Transform longer than shared memory

Problem: A Fourier transform on the device is computed in passes over device memory, because its points do not fit into the shared memory of one workgroup or are not kept there.

Search words: fft, four-step, radix, out-of-core

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a dispatch for each stage of radix 2
- **B** `ffx-038`: a dispatch for every four stages, fewer in the last one: each lane loads 16 points and does radix 16 in registers, without shared memory
- **C** `vkfft-027`: one pass for 4,096 points: a workgroup loads them all, does every stage in shared memory and stores them
- **D** `vkfft-001` + `fftw-027`: two passes of 64 x 64 points; a workgroup takes 16 neighbouring columns
- **E** `vkfft-001`: two passes of 256 x 256 points, one column for each workgroup
- **F** `vkfft-001` + `fftw-027`: 256 x 256, 4 neighbouring columns
- **G** `vkfft-001` + `fftw-027`: 256 x 256, 16 columns
- **H** `vkfft-001` + `fftw-027`: three passes of 64 x 32 x 32, 64 columns
- **I** `vkfft-001` + `fftw-027`: two passes of 512 x 512, 4 columns
- **J** `vkfft-001` + `fftw-027`: 512 x 512, 8 columns
- **K** `vkfft-001` + `fftw-027`: three passes of 64 x 64 x 64, 16 columns
- **L** `vkfft-001` + `fftw-027`: 64 x 64 x 64, 64 columns
- **M** `vkfft-001`: two passes of 1,024 x 1,024, one column
- **N** `vkfft-001` + `fftw-027`: 1,024 x 1,024, 4 columns
- **O** `vkfft-001` + `fftw-027`: three passes of 128 x 128 x 64, 16 columns
- **P** `vkfft-001` + `fftw-027`: 128 x 128 x 64, 32 columns
- **Q** `vkfft-001`: two passes of 2,048 x 2,048, one column
- **R** `vkfft-001` + `fftw-027`: 2,048 x 2,048, 2 columns
- **S** `vkfft-001` + `fftw-027`: three passes of 256 x 128 x 128, 8 columns
- **T** `vkfft-001` + `fftw-027`: 256 x 128 x 128, 16 columns
- **U** `vkfft-001`: two passes of 4,096 x 4,096, one column
- **V** `vkfft-001` + `fftw-027`: three passes of 256 x 256 x 256, 8 columns
- **W** `vkfft-001` + `fftw-027`: 256 x 256 x 256, 16 columns

## Go straight to

- size: 2^12 points: **C** (`vkfft-027`). Gain over A 13x, B 4.9x, D 3.0x.
- size: 2^16 points: **G** (`vkfft-001` + `fftw-027`). Gain over A 6.4-7.1x, B 1.81-2.5x, E 2.2-6.6x, F 0.92x, H 2.1-2.9x.
- size: 2^18 points: **J** (`vkfft-001` + `fftw-027`). Gain over A 5.7-8.5x, B 2.3-2.4x, I 1.46-1.62x, K 1.54-1.61x, L 2.2-2.4x.
- size: 2^20 points: **O** (`vkfft-001` + `fftw-027`). Gain over A 4.5-6.3x, B 1.60-1.68x, M 3.4-6.5x, N 1.06-1.35x, P 1.41x.
- size: 2^22 points: **T** (`vkfft-001` + `fftw-027`). Gain over A 5.7x, B 2.2x, Q 10x, R 4.1x, S 1.34x.
- size: 2^24 points: **W** (`vkfft-001` + `fftw-027`). Gain over U 7.4x, V 1.01x.

## Notes

- See the path `transform-inside-a-workgroup` if the points fit into shared memory; if each stage is still a dispatch of its own, first move all stages into one workgroup as here, then choose its form there.
- See the path `transform-a-little-too-long-for-shared-memory` if the points still fit into the registers of a workgroup.
- See the path `transform-result-in-wrong-order` if a pass of its own puts the result in order.
- Shared memory must hold the length of a pass times the number of columns. If only two or four columns fit beside a long pass, one pass more with 16 columns was better.
- All versions write to another buffer in each pass, so that the result comes out in order. With more than one pass they need a second buffer of the size of the data.
- Not exactly the same result: within rounding.
