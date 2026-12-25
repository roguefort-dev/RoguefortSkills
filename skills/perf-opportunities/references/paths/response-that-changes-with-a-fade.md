# Response that changes with a fade

Problem: A convolution in equal blocks gets another response while sound runs through it; for one block the old and the new output are faded into each other.

Search words: crossfade, partitioned convolution, reverb, click

## Versions

- **A**: two complete convolutions, each with its own forward transform, its own past spectra and its own sum
- **B**: one forward transform and one ring of past spectra for both; the sums for the old and the new response are formed one after the other
- **C** `tan-028`: the same, but one pass reads each past spectrum once and adds to both sums
- **D** `tan-028`: parts that are equal in both responses are added up once, the sum is copied, and only the rest runs as in C. Not if it is not known which parts of the two responses are equal.

## Go straight to

- shape: the whole response is another one: **C** (`tan-028`). Gain over A 1.17-1.25x, B 0.99-1.24x.
- shape: the beginning stays, the rest is another one: **D** (`tan-028`). Gain over A 1.26-1.86x, B 1.25-1.73x, C 1.06-1.49x.
  - If it is not known which parts of the two responses are equal: **C** (`tan-028`). Gain over A 0.90-1.35x, B 0.95-1.27x.
- Anything else: **C** (`tan-028`), the best over all measured cases without special needs. Gain over A 0.90-1.35x.

## Notes

- See the path `filter-chain-that-changes-with-a-fade` if short filters run one behind the other and only some of them change.
- See the path `response-replaced-while-the-sound-goes-on` if the transforms of the new response are what takes too long.
- The spectra of the new response were ready before the clock started.
- All versions still need two inverse transforms for a block with a fade.
- Compare the parts when the new response is transformed, not in each block.
