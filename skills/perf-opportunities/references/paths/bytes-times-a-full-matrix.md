# Bytes times a full matrix

Problem: Multiply a vector of unsigned bytes (0 to 127) with a full matrix of signed bytes; the results have 32 bits.

Search words: dot product, matrix vector, vnni, maddubs, neural network

## Versions

- **A**: two plain loops, the compiler may turn the inner one into lanes
- **B**: for each output one running sum of 32-bit lanes, made with byte multiply-add and pairwise widening. Needs AVX2.
- **C** `highway-082`: the same, the lanes are added at the end by halves. Needs AVX2.
- **D** `redis-116`: three running sums for each output. Needs AVX2.
- **E** `highway-073`: two products of 16 bits are added before they are widened. Not if weights can lie outside -64 to 64: the sums of 16 bits overflow then. Needs AVX2.
- **F** `cmsisdsp-020`: four outputs at once share each load of the input, their sums are added up together. Needs AVX2.
- **G** `liquiddsp-069` + `opus-093`: weights stored in columns of four inputs; four input bytes are spread and multiplied for all outputs. Needs a storage order of its own. Needs AVX2.
- **H** `liquiddsp-069` + `opus-093` + `highway-073`: the same, two products of 16 bits are added before they are widened. Not if weights can lie outside -64 to 64: the sums of 16 bits overflow then. Needs a storage order of its own. Needs AVX2.
- **I** `ffmpeg-168`: one running sum with the dot-product instruction. Needs AVX-512.
- **J** `ffmpeg-168` + `redis-116`: the dot-product instruction with three running sums. Needs AVX-512.
- **K** `ffmpeg-168` + `redis-116`: the dot-product instruction with four running sums. Needs AVX-512.
- **L** `ffmpeg-168` + `cmsisdsp-020`: the dot-product instruction, four outputs at once. Needs AVX-512.
- **M** `ffmpeg-168` + `liquiddsp-069`: the dot-product instruction over columns of four inputs. Needs AVX-512. Needs a storage order of its own.

## Go straight to

- shape: one output; size: 64 inputs: **D** (`redis-116`). Gain over A 1.02-1.25x, B 1.01-1.04x, C 1.00-1.04x, E 1.00-1.01x, I 1.01-1.02x, J 0.97-1.00x, K 0.98-0.99x.
  - On a processor without AVX2: **A**.
- shape: one output; size: a thousand inputs or more: **K** (`ffmpeg-168` + `redis-116`). Gain over A 1.99-16x, B 1.33-2.8x, C 1.23-2.8x, D 1.00-1.27x, E 1.07-1.53x, I 1.55-2.7x, J 0.92-1.09x.
  - On a processor without AVX-512: **D** (`redis-116`). Gain over A 9.9-13x, B 1.21-1.29x, C 1.09-1.12x, E 0.95-0.97x.
    - On a processor without AVX2: **A**.
- shape: 16 outputs; size: 32 inputs:
  - Compiled for plain x86-64: **J** (`ffmpeg-168` + `redis-116`). Gain over A 6.9x, B 1.45x, C 1.45x, D 1.73x, E 1.01x, F 1.16x, G 1.16x, H 1.14x, I 1.43x, K 1.72x, L 1.24x, M 1.09x.
    - On a processor without AVX-512: **E** (`highway-073`). Gain over A 6.8x, B 1.43x, C 1.44x, D 1.71x, F 1.14x, G 1.15x, H 1.13x.
      - If weights can lie outside -64 to 64: the sums of 16 bits overflow then: **F** (`cmsisdsp-020`). Gain over A 6.0x, B 1.25x, C 1.26x, D 1.50x, G 1.00x.
        - On a processor without AVX2: **A**.
  - Compiled with AVX-512 allowed: **E** (`highway-073`). Gain over A 2.8x, B 1.43x, C 1.44x, D 1.30x, F 1.23x, G 1.07x, H 1.00x, I 1.41x, J 1.11x, K 1.30x, L 1.19x, M 1.03x.
    - If weights can lie outside -64 to 64: the sums of 16 bits overflow then: **J** (`ffmpeg-168` + `redis-116`). Gain over A 2.5x, B 1.29x, C 1.29x, D 1.17x, F 1.10x, G 0.96x, I 1.27x, K 1.17x, L 1.06x, M 0.92x.
- shape: 16 outputs; size: a hundred inputs or more: **L** (`ffmpeg-168` + `cmsisdsp-020`). Gain over A 2.6-25x, B 1.71-3.0x, C 1.28-3.1x, D 1.11-2.0x, E 1.05-1.70x, F 0.99-1.37x, G 1.00-2.4x, H 0.95-1.31x, I 1.60-2.5x, J 1.00-1.53x, K 0.98-1.66x, M 1.20-2.4x.
  - On a processor without AVX-512: **F** (`cmsisdsp-020`). Gain over A 13-19x, B 1.57-1.93x, C 1.23-1.42x, D 1.08-1.47x, E 1.01-1.24x, G 0.97-1.12x, H 0.87-0.96x. Slower than H in "16 outputs, 1024 inputs" (compiled for plain x86-64).
    - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `mostly-zero-bytes-times-a-small-matrix` if most inputs are zero, as behind a layer that clamps its values: there the zeros are skipped.
- See the path `dot-of-four-floats` if the numbers are floats and the matrix has four rows.
- Input bytes above 127 overflow the 16-bit products of byte multiply-add; the dot-product instruction has no such limit.
- The dot-product instruction needs VNNI beside AVX-512 (or AVX-VNNI).
- The loops expect a number of inputs that is a multiple of 32: fill up with zeros.
- F and L take four outputs at a time, G, H and M were written for 16 outputs: treat other numbers of outputs apart.
