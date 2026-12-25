# Chances moved towards a symbol

Problem: Update the chances of up to 16 symbols after one of them was coded: those on one side of it grow, the others shrink.

Search words: arithmetic coder, cdf, range coder

## Versions

- **A**: two loops, split at the symbol
- **B** `volk-006`: one loop; a comparison selects which way each chance moves
- **C** `volk-006`: the same with vectors by hand, always over 16 places

## Go straight to

- size: 3 to 16 symbols: **C** (`volk-006`). Gain over A 3.6-11x, B 3.6-8.8x.

## Notes

- See the path `symbols-through-an-arithmetic-coder` if the whole coder is the question.
- C needs tables of 16 places; unused ones hold zero and stay zero.
- With 3 and 8 symbols B was no faster than A.
