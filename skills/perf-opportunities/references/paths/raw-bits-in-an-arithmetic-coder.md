# Raw bits in an arithmetic coder

Problem: Send numbers of 1 to 14 plain bits, whose chances are even, through an arithmetic coder.

Search words: bypass, range coder, raw bits, cabac

## Versions

- **A**: each bit is coded like any symbol, with a chance of one half
- **B** `opus-038`: each bit has an entry of its own: the range is halved by a shift, and the bit is tested
- **C** `opus-038`: the same, with a mask made from the bit in place of the test
- **D** `x264-054`: up to 8 bits are coded at once with one product. Not if the format of the stream is given.

## Go straight to

- size: any: **D** (`x264-054`). Gain over A 2.2-5.5x, B 1.08-3.5x, C 1.24-3.9x.
  - If the format of the stream is given: **B** (`opus-038`). Gain over A 1.47-2.1x, C 1.08-1.15x.

## Notes

- See the path `symbols-through-an-arithmetic-coder` if symbols with uneven chances are the question.
- Not exactly the same result: within the bytes that are written: those of D differ and need a decoder made for them; A, B and C write the same.
