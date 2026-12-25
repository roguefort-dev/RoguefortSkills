# Long response under a deadline

Problem: Run a signal through a long response in blocks of 64 samples; each block must be ready in time.

Search words: partitioned convolution, reverb, overlap-save, real-time

## Versions

- **A**: each output is the sum over the whole response
- **B**: each block runs one transform over the whole response
- **C** `liquiddsp-007`: transforms of blocks as long as the response. Not if the output must not come a large block later (about 1,000 samples in F and G, the length of the response in C).
- **D** `speexdsp-060`: the response in parts of 64 samples, each transformed once; one forward and one inverse transform for each block
- **E** `speexdsp-060` + `kfr-054`: the same, but the sum over the older blocks is formed after the output is handed out
- **F** `speexdsp-060`: parts of 1,024 samples; every 16th block does all the work. Not if the output must not come a large block later (about 1,000 samples in F and G, the length of the response in C).
- **G** `speexdsp-060` + `tigerbeetle-091`: parts of 1,024 samples; the transforms stay in one block, the products are spread over the next blocks. Not if the output must not come a large block later (about 1,000 samples in F and G, the length of the response in C).
- **H** `speexdsp-060`: parts of 64 for the beginning and parts of 1,024 for the rest, whose work falls into one block
- **I** `speexdsp-060` + `tigerbeetle-091`: both sizes of parts, and the work of the large ones is spread over the next 16 blocks

## Go straight to

- use: mean time of a block; size: response of about 1,000 samples: **F** (`speexdsp-060`). Gain over A 5.0-7.5x, B 19x, C 1.24-1.27x, D 1.36-1.40x, E 1.40-1.43x, G 0.99-1.00x, H 1.37-1.43x, I 1.33-1.43x.
  - If the output must not come a large block later (about 1,000 samples in F and G, the length of the response in C): **D** (`speexdsp-060`). Gain over A 3.7-5.3x, B 14x, E 1.00-1.06x, H 1.01-1.02x, I 0.98-1.02x.
- use: mean time of a block; size: response of about 8,000 samples: **F** (`speexdsp-060`). Gain over A 44-48x, B 149-158x, C 1.25-1.34x, D 3.6-4.6x, E 3.6-4.5x, G 0.99-1.00x, H 2.1-2.2x, I 2.4-2.6x.
  - If the output must not come a large block later (about 1,000 samples in F and G, the length of the response in C): **H** (`speexdsp-060`). Gain over A 21-22x, B 69-74x, D 1.70-2.1x, E 1.70-2.1x, I 1.15-1.19x.
- use: the slowest block; size: response of about 1,000 samples: **D** (`speexdsp-060`). Gain over A 3.7-5.3x, B 14x, C 14-15x, E 1.00-1.06x, F 11-12x, G 11x, H 1.02-1.04x, I 1.00-1.02x.
- use: the slowest block; size: response of about 8,000 samples:
  - Compiled for plain x86-64: **I** (`speexdsp-060` + `tigerbeetle-091`). Gain over A 12x, B 36x, C 38x, D 1.11x, E 1.09x, F 3.8x, G 3.2x, H 4.0x.
  - Compiled with AVX-512 allowed: **D** (`speexdsp-060`). Gain over A 12x, B 44x, C 47x, E 1.00x, F 4.4x, G 3.8x, H 4.6x, I 1.26x.
- use: time until the output of the slowest block is ready: **E** (`speexdsp-060` + `kfr-054`). Gain over A 4.9-459x, B 19-1858x, C 19-1897x, D 1.32-38x, F 15-42x, G 15-16x, H 1.37-43x, I 1.32-7.2x.
- use: mean time of a block; size: response of about 65,000 samples: **C** (`liquiddsp-007`). Gain over A 216-280x, B 954-979x, D 14-23x, E 14-23x, F 1.37-1.62x, G 1.32-1.61x, H 2.0-2.5x, I 2.3-2.8x.
  - If the output must not come a large block later (about 1,000 samples in F and G, the length of the response in C): **H** (`speexdsp-060`). Gain over A 108-114x, B 389-487x, D 7.1-9.5x, E 7.2-9.4x, I 1.13-1.15x.
- use: the slowest block; size: response of about 65,000 samples: **I** (`speexdsp-060` + `tigerbeetle-091`). Gain over A 58-64x, B 218-262x, C 226-267x, D 3.8-5.3x, E 3.8-5.2x, F 5.8x, G 2.2x, H 5.8-6.0x.
- Anything else: **I** (`speexdsp-060` + `tigerbeetle-091`), the best over all measured cases without special needs. Gain over A 3.7-100x.

## Notes

- See the path `long-smooth-filter` if the filter is smooth and symmetric and no deadline counts.
- See the path `response-replaced-while-the-sound-goes-on` if the convolution runs in parts already and its response is replaced while it runs.
- Spreading does not make the mean time shorter. I even needs a first part of twice the length, so H is faster in the mean.
- Not exactly the same result: within rounding; the versions that delay give the same values later.
