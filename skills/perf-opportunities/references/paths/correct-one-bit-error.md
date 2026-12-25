# Correct one bit error

Problem: Correct one wrong bit in a code word of 64 data bits and 8 check bits, and report words with two wrong bits.

Search words: hamming, ecc, syndrome, parity

## Versions

- **A**: for each of the 72 places, the error is built, its syndrome computed and compared
- **B** `liquiddsp-031`: the syndromes of all 72 places stand in a table, which is searched
- **C** `ffmpeg-070`: a table indexed by the syndrome gives the place; branches for the kinds of result
- **D** `ffmpeg-070`: a table indexed by the syndrome gives the mask to flip and the verdict, without a branch

## Go straight to

- size: any; hits: from no wrong words up to all of them: **D** (`ffmpeg-070`). Gain over A 0.94-21x, B 0.92-3.7x, C 0.93-5.5x.

## Notes

- C and D need a table of 256 places for 8 check bits; it doubles with each check bit.
