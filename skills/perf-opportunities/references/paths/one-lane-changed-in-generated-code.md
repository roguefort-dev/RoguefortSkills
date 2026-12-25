# One lane changed in generated code

Problem: Generated code writes one lane of a vector that lies in memory, and the next operation needs the whole vector.

Search words: store forwarding, partial write

## Versions

- **A**: the lane is stored, then the whole vector is loaded again
- **B** `pcsx2-025`: the vector stays in a register, and a blend puts the lane in. Not if a processor without SSE4.1 must run it.

## Go straight to

- size: any: **B** (`pcsx2-025`). Gain over A 16x.
  - If a processor without SSE4.1 must run it: **A**.

## Notes

- For the lowest lane movss between two registers does the same without SSE4.1.
- The code that writes code must know for each register whether memory is out of date, and store it before anything else reads there.
