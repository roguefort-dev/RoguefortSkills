# Lanes shifted by a late count

Problem: Shift all lanes of vectors by a count that is known only when the program runs.

Search words: variable shift, vector shift, modulo

## Versions

- **A**: a switch over all counts with a shift by a constant in each arm, for every register
- **B**: the switch once around the loop over the registers
- **C** `vectorscan-092`: the shift instruction that takes its count from a register
- **D** `vectorscan-092`: the shift instruction with a count for each lane. Needs AVX2.
- **E** `fmt-037`: a multiplication by a power of two from a table
- **F**: lane after lane with a normal shift

## Go straight to

- size: one register for each count: **C** (`vectorscan-092`). Gain over A 1.67-7.3x, B 1.25-8.1x, D 1.00-1.05x, E 1.31-1.33x, F 1.06-1.28x.
- size: many registers for each count: **D** (`vectorscan-092`). Gain over A 4.1-8.9x, B 0.99-1.77x, C 1.03-1.87x, E 2.3-3.0x, F 1.78-3.0x.
  - On a processor without AVX2: **C** (`vectorscan-092`). Gain over A 7.2-8.6x, B 0.97-1.71x, E 2.9x, F 2.9x.
- Anything else: **C** (`vectorscan-092`), the best over all measured cases without special needs. Gain over A 1.67-8.6x.

## Notes

- Say what a count as large as the lane or larger must give. The vector shifts give zero; a normal shift takes the count modulo the width.
- E can only shift to the left, and its table needs a zero for counts as large as the lane or larger.
