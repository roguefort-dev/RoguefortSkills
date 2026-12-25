# Rising labels in the ranges of a state

Problem: One state has a sorted list of ranges of letters: find the range for each letter of a rising list.

Search words: regex, dfa, cursor

## Versions

- **A**: the ranges are compared from the first one on for each letter
- **B**: a search by halves over all ranges for each letter
- **C** `netty-008`: a search by halves from the range of the last letter to the end. Not if the letters do not come in rising order.
- **D**: the comparison goes on at the range of the last letter. Not if the letters do not come in rising order.
- **E** `netty-008`: steps of doubled length from the range of the last letter, then a search by halves in the last step. Not if the letters do not come in rising order.

## Go straight to

- size: 10 ranges or fewer: **D**. Gain over A 1.04-3.6x, B 1.13-3.3x, C 1.32-6.7x, E 1.11-1.16x.
  - If the letters do not come in rising order: **A**. Gain over B 0.89-1.11x. Slower than B in "10 ranges, 200 rising labels, ns per label" (compiled with AVX-512).
- size: hundreds of ranges; rate: a handful of letters: **B**. Gain over A 6.6-6.7x, C 1.49-1.59x, D 2.1x, E 1.36-1.40x.
- size: hundreds of ranges; rate: dozens of letters or more: **D**. Gain over A 13-67x, B 1.41-6.0x, C 1.92-9.8x, E 1.22-1.32x.
  - If the letters do not come in rising order: **B**. Gain over A 8.9-14x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.90-14x. Slower than A in "2 ranges, 20 rising labels, ns per label" (compiled with AVX-512).

## Notes

- See the path `state-table-of-a-pattern` if the letters come in any order, as in a text.
- D is slow if the letters lie far apart: it passes every range between two of them. E is the safe choice when the distances are not known.
