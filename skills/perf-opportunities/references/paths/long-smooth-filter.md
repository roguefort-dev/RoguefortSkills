# Long smooth filter

Problem: Smooth a signal with a long symmetric filter.

Search words: gaussian, box filter, fir, moving average, recursive filter

## Versions

- **A**: each output is the sum over all taps
- **B** `opus-056`: the two samples with the same weight are added first, then multiplied once
- **C** `cmsisdsp-007`: 8 outputs are formed at once, so each weight is loaded once for all
- **D** `libvips-084`: 8 boxes, each with a running sum. Not exact.
- **E** `liquiddsp-007`: blocks through a transform
- **F** `ares-031`: three recursive sections in a row; the phase differs too. Not exact. Not if the weights do not follow a bell curve.
- **G** `libjxl-115`: three cosines, each kept up by a recursion. Not exact. Not if the weights do not follow a bell curve.

## Go straight to

- size: about 9 taps: **C** (`cmsisdsp-007`). Gain over A 1.32-1.91x, B 2.5-4.5x, D 7.2-13x, E 4.0-6.5x, F 2.8-4.6x, G 2.1-3.7x.
- size: about 33 taps: **C** (`cmsisdsp-007`). Gain over A 1.32x, B 1.15-1.56x, D 3.5-6.4x, E 2.1-3.4x, F 1.33-2.2x, G 1.01-1.77x.
- size: about 129 taps: **G** (`libjxl-115`). Gain over A 1.26-4.0x, B 1.05-2.8x, C 1.42-2.8x, D 3.4-3.6x, E 1.85-2.7x, F 1.22-1.30x.
  - If the result must be exact:
    - Compiled for plain x86-64: **E** (`liquiddsp-007`). Gain over A 1.51-1.89x, B 1.03-1.29x, C 1.06-1.33x.
    - Compiled with AVX-512 allowed: **B** (`opus-056`). Gain over A 1.20x, C 1.32-1.39x, E 1.77-2.2x.
- size: about 1,000 taps: **G** (`libjxl-115`). Gain over A 7.4-28x, B 5.8-19x, C 7.3-20x, D 2.9-3.6x, E 2.2-6.2x, F 1.05-1.27x.
  - If the result must be exact: **E** (`liquiddsp-007`). Gain over A 1.37-12x, B 1.06-7.7x, C 1.32-8.1x.
- Anything else: **C** (`cmsisdsp-007`), the best over all measured cases without special needs. Gain over A 0.86-1.91x. Slower than A in "1025 taps, 131072 samples, 128 MB" (compiled with AVX-512).

## Notes

- See the path `long-response-under-a-deadline` if the filter has no simple shape and each block has a deadline.
- The sum of two samples must fit the type before the product in B.
- D needs weights that only fall from the middle to both ends.
- The recursion of G never forgets a rounding error: use 64-bit numbers for its state.
- Not exactly the same result: within rounding; versions marked approximate have a slightly different response.
