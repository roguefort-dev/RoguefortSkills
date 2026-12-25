# Round down in generated code

Problem: Generated code rounds four floats down to whole numbers.

Search words: roundps, floor, sse4, cpu feature

## Versions

- **A**: conversion to integers and back, then 1 is subtracted where the result is larger than the input. Not if a number can lie outside of the range of a 32-bit integer, or be infinite or NaN, or the sign of a zero counts.
- **B** `pcsx2-184`: the program asks the processor for SSE4.1 when it writes the code, and uses roundps. Not if a processor without SSE4.1 must run it.

## Go straight to

- size: any: **B** (`pcsx2-184`). Gain over A 2.0x.
  - If a processor without SSE4.1 must run it: **A**.

## Notes

- The question belongs to the time when code is written: one test there, none in the code itself.
