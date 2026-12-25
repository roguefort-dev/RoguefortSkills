# Rotate lanes by a count

Problem: Rotate the numbers or bytes of one vector by a count that is known only at run time.

Search words: permute, pshufb, variable rotate

## Versions

- **A**: one lane at a time
- **B**: the vector is stored twice in a row and read again at an offset
- **C**: a switch between eight shuffles with fixed patterns. Not if the processor has no shuffle with a pattern from a register (AVX2 for numbers, SSSE3 for bytes).
- **D**: two shifts of a 128-bit number and an OR
- **E** `ispc-008`: one shuffle, its pattern is computed from the count. Not if the processor has no shuffle with a pattern from a register (AVX2 for numbers, SSSE3 for bytes).
- **F** `ispc-008`: one shuffle, its pattern comes from a table with a row for each count. Not if the processor has no shuffle with a pattern from a register (AVX2 for numbers, SSSE3 for bytes).
- **G** `blake3-028` + `ffmpeg-170`: one byte shuffle, its pattern is read at an offset from one short row. Not if the processor has no shuffle with a pattern from a register (AVX2 for numbers, SSSE3 for bytes).

## Go straight to

- shape: eight 32-bit numbers: **E** (`ispc-008`). Gain over A 3.9-9.2x, B 5.6-12x, C 1.46-12x, F 0.89-3.3x. Slower than F in "eight numbers, counts at random: ns per vector" (compiled for plain x86-64).
  - If the processor has no shuffle with a pattern from a register (AVX2 for numbers, SSSE3 for bytes): **A**. Gain over B 1.22-2.6x.
- shape: sixteen bytes: **F** (`ispc-008`). Gain over A 9.2-20x, B 10-14x, D 2.5-3.6x, G 0.87-1.17x. Slower than G in "sixteen bytes, the same count: ns per vector" (compiled for plain x86-64).
  - If the processor has no shuffle with a pattern from a register (AVX2 for numbers, SSSE3 for bytes): **D**. Gain over A 2.8-8.0x, B 3.6-4.2x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `rotate-by-a-secret-amount` if the count must stay secret.
