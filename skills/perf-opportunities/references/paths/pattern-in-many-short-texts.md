# Pattern in many short texts

Problem: Find the first place in a text where one of a few alternatives begins; an alternative is a list of sets of characters.

Search words: multi-pattern, prefilter, first byte, regex

## Versions

- **A**: at every place each alternative is tried character by character, up to the end of the text
- **B** `v8-032`: the loop ends when the rest of the text is shorter than the shortest alternative
- **C** `v8-032` + `v8-086`: as B, and four characters are read as one number, masked and compared before an alternative is tried. Not if an alternative has fewer than four characters.
- **D** `v8-032` + `memchr-006`: as B, and a table of 256 entries tells whether the character some places ahead can be in a match; if not, the loop skips these places
- **E** `v8-032` + `v8-086` + `memchr-006`: the skip by the table first, then the masked compare. Not if an alternative has fewer than four characters.
- **F** `v8-032` + `v8-086` + `vectorscan-080`: as C, but a hit of the masked compare counts as a match without another test. Not if there are several alternatives, or more than four places, or the masked compare lets other texts through. Not if an alternative has fewer than four characters.

## Go straight to

- size: texts of 1 to 8 characters:
  - Compiled for plain x86-64: **C** (`v8-032` + `v8-086`). Gain over A 1.25-3.6x, B 1.02-1.46x, D 0.83-1.28x, E 0.79-1.02x, F 0.96x. Slower than D in "texts of 1 to 8 characters, a word of 4 letters in any case" (compiled for plain x86-64), E in "texts of 1 to 8 characters, a word of 4 letters in any case" (compiled for plain x86-64).
    - If an alternative has fewer than four characters: **D** (`v8-032` + `memchr-006`). Gain over A 1.50-3.4x, B 0.99-1.26x.
  - Compiled with AVX-512 allowed: **D** (`v8-032` + `memchr-006`). Gain over A 1.57-3.6x, B 0.97-1.28x, C 0.81-1.21x, E 0.82-1.05x, F 1.14x. Slower than C in "texts of 1 to 8 characters, five words, nothing in common" (compiled with AVX-512), E in "texts of 1 to 8 characters, five words, nothing in common" (compiled with AVX-512).
- size: texts of 40 characters or more; shape: one word of 8 letters: **D** (`v8-032` + `memchr-006`). Gain over A 3.0-4.0x, B 3.4-3.7x, C 1.21-1.60x, E 0.88-1.00x. Slower than E in "texts of 4,000, one word of 8 letters" (compiled for plain x86-64).
- size: texts of 40 characters or more; shape: several words: **C** (`v8-032` + `v8-086`). Gain over A 2.5-4.6x, B 2.5-5.2x, D 1.48-3.1x, E 1.00-2.4x.
  - If an alternative has fewer than four characters: **D** (`v8-032` + `memchr-006`). Gain over A 1.42-2.2x, B 1.43-2.0x.
- size: texts of 40 characters or more; shape: one word of 4 letters, upper or lower case:
  - Compiled for plain x86-64: **F** (`v8-032` + `v8-086` + `vectorscan-080`). Gain over A 2.4-3.3x, B 2.3-3.2x, C 1.09-1.26x, D 1.23-1.52x, E 1.20-1.61x.
    - If there are several alternatives, or more than four places, or the masked compare lets other texts through: **C** (`v8-032` + `v8-086`). Gain over A 2.2-2.6x, B 2.1-2.5x, D 1.12-1.20x, E 1.10-1.28x.
      - If an alternative has fewer than four characters: **D** (`v8-032` + `memchr-006`). Gain over A 1.95-2.1x, B 1.86-2.1x.
  - Compiled with AVX-512 allowed: **C** (`v8-032` + `v8-086`). Gain over A 2.2-2.5x, B 2.4-3.2x, D 1.10-1.18x, E 0.99-1.06x, F 0.96-1.00x.
    - If an alternative has fewer than four characters: **D** (`v8-032` + `memchr-006`). Gain over A 1.91-2.2x, B 2.1-2.9x.
- size: texts of 40 characters or more; hits: sets of common letters, so a match comes soon: **D** (`v8-032` + `memchr-006`). Gain over A 1.51-4.0x, B 1.42-3.8x, C 0.95-1.52x, E 0.99-1.26x.
- Anything else: **D** (`v8-032` + `memchr-006`), the best over all measured cases without special needs. Gain over A 1.42-4.0x.

## Notes

- The table of the skip holds all characters that any alternative allows at the places it covers; choose the places so that few common letters are in it.
- The mask is exact only if each set has the characters that differ in the masked bits and all of them, such as the two cases of a letter.
