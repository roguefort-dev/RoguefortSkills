# Lanes chosen by a comparison

Problem: Take each lane from one of two vectors, as a comparison says.

Search words: blend, select, conditional

## Versions

- **A**: the top bit of each lane is spread by an arithmetic shift, then AND and OR
- **B** `duckstation-196`: the result of the comparison is used as it is with AND and OR
- **C**: the result of the comparison is used as it is with XOR, AND, XOR
- **D**: the blend instruction, which looks only at the top bit. Not on a processor without SSE4.1.
- **E**: the shift, AND and OR with 8 lanes. Needs AVX2.
- **F** `duckstation-196`: the comparison used as it is, 8 lanes. Needs AVX2.
- **G**: the blend instruction with 8 lanes. Needs AVX2.

## Go straight to

- shape: the mask comes from a comparison: **A**. Gain over B 0.96-1.00x, C 0.96-1.00x, D 1.01x, E 0.91-0.99x, F 0.91-1.00x, G 0.90-0.99x.
- shape: only the top bit of each lane is right: **A**. Gain over D 0.98-1.01x, E 0.90-0.98x, G 0.92-0.99x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Without a comparison before it, only A, D, E and G are correct if nothing but the top bit is right.
