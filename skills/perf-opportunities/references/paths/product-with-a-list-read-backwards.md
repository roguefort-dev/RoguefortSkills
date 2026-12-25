# Product with a list read backwards

Problem: Add up the products of one list read forwards and another one read backwards (32-bit floats), as a filter does.

Search words: convolution, fir, dot product, permute

## Versions

- **A**: one product after the other
- **B** `ffmpeg-167`: 8 numbers of the second list are loaded forwards and turned round in the register. Needs AVX2.
- **C** `ffmpeg-167` + `ffmpeg-158`: two halves of 4 numbers are loaded in exchanged order, and each is turned round. Needs AVX2.
- **D** `cmsisdsp-032`: a gather instruction with falling offsets loads 8 numbers. Needs AVX2.

## Go straight to

- size: any: **B** (`ffmpeg-167`). Gain over A 3.7-13x, C 1.00-1.27x, D 2.7-5.3x.
  - On a processor without AVX2: **A**.

## Notes

- See the path `read-a-list-backwards` if the list is only turned round.
- The vector versions multiply and add with one instruction (FMA), which nearly every processor with AVX2 has: test for both.
- Not exactly the same result: within rounding: the products are added in another order.
