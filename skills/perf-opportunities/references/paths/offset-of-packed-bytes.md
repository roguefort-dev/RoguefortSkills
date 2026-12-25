# Offset of packed bytes

Problem: Small numbers are packed as bytes into 32-bit words; subtract the same small offset from each of them without vector instructions, which gives signed bytes.

Search words: guard bit, zero point, bias, borrow, int8

## Versions

- **A**: each byte is shifted out of the word, reduced and put back
- **B** `dolphin-307`: bytes 0 and 2 in one word, 1 and 3 in another, with a free bit above each; one subtraction for each word
- **C** `ggmlvk-024`: the highest bit of each byte is set, one subtraction for the whole word, the bit is flipped back. Not if a byte can have its highest bit set.
- **D** `ggmlvk-024`: the same with 8 bytes in a 64-bit word. Not if a byte can have its highest bit set.
- **E**: as C for any byte: set the highest bits, subtract, then flip them back only where they were clear before

## Go straight to

- size: any: **D** (`ggmlvk-024`). Gain over A 3.7-4.4x, B 2.7-3.1x, C 1.71-1.94x, E 1.97-2.2x.
  - If a byte can have its highest bit set: **E**. Gain over A 1.82-1.99x, B 1.36-1.40x.

## Notes

- See the path `offset-of-packed-bytes-in-a-long-loop` if the words lie in an array and the compiler may use vector instructions.
- See the path `add-packed-pixels` if the fields are not bytes, or the result must stop at a limit.
- C and D go wrong without a warning if a byte has its highest bit set: that byte is wrong and it takes one from its neighbour. The offset itself must not have the highest bit set.
- E was measured with 4 bytes at a time only.
