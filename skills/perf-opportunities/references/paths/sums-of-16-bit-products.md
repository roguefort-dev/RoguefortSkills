# Sums of 16 bit products

Problem: Multiply packed rows and columns of 16-bit numbers and add the products up into 32-bit sums (the inner part of a product of matrices).

Search words: dot product, gemm, pmaddwd, micro-kernel, quantized

## Versions

- **A**: each number is made wide, multiplied and added; the compiler makes the vectors
- **B**: the same with vectors by hand, two sums for each output
- **C** `ffmpeg-176`: two steps are interleaved in the loop, for the instruction that multiplies pairs and adds them
- **D** `ffmpeg-198` + `ffmpeg-176`: the packing already stores two steps side by side, and the loop loads them as pairs

## Go straight to

- size: 7 to 1,024 steps; use: a packed block is used 1 to 64 times: **D** (`ffmpeg-198` + `ffmpeg-176`). Gain over A 1.40-4.9x, B 1.28-3.5x, C 1.09-1.51x.

## Notes

- The sums have 32 bits. If one overflows, it wraps in the same way in every version.
- With an odd number of steps the last one gets a partner of zeros.
- The time for the packing is part of all measured times.
