# Few bytes around a hit

Problem: Test up to eight bytes at a place in a text: each must be equal to a value under a mask, or must not be. Bytes behind the end of the text count as passed.

Search words: xor, prefix match, page boundary

## Versions

- **A**: one byte after the other, with a test for the end at each
- **B** `croaring-054`: the bytes that must be equal are compared as one masked 64-bit word, the others one by one
- **C** `vectorscan-081`: one masked word for both: an XOR with the wanted values gives zero bytes where they are equal, and a second mask says where that is wanted; near the end byte after byte
- **D** `vectorscan-081` + `vectorscan-070`: the same word near the end too: the bytes that exist are copied into it, and unknown ones are cleared from the result
- **E** `vectorscan-081` + `vectorscan-070`: the same with one branch for both kinds instead of two
- **F** `dav1d-046`: eight byte lanes are compared at once, and the mask of the results is compared with the wanted one
- **G** `vectorscan-081` + `vectorscan-070`: as D, but near the end the last eight bytes of the text are loaded and shifted

## Go straight to

- shape: all eight bytes inside the text; hits: most candidates fail: **C** (`vectorscan-081`). Gain over A 3.5-6.6x, B 1.13-1.42x, D 1.04-1.12x, E 0.98-1.78x, F 0.97-1.65x, G 1.05-1.15x.
- shape: all eight bytes inside the text; hits: most candidates pass: **E** (`vectorscan-081` + `vectorscan-070`). Gain over A 1.74-1.86x, B 1.52-1.56x, C 1.21-1.24x, D 1.26-1.27x, F 1.06-1.16x, G 1.26-1.28x.
- shape: about one candidate in four lies near the end of the text: **G** (`vectorscan-081` + `vectorscan-070`). Gain over A 1.19-2.5x, B 1.42-1.64x, C 1.08-1.23x, D 1.20-1.51x, E 1.06-1.65x, F 1.12-1.75x.
- Anything else: **C** (`vectorscan-081`), the best over all measured cases without special needs. Gain over A 1.11-6.6x.

## Notes

- G needs a text of at least eight bytes; shorter ones are copied as in D.
