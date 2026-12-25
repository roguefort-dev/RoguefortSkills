# Small angle between two signals

Problem: Find the angle between a complex sample and its reference; the angle is nearly always small and serves as an error signal.

Search words: pll, atan2, phase detector, carrier recovery, small angle

## Versions

- **A**: atan2 of the library on the product of the sample and the conjugate of the reference
- **B** `astcenc-045`: one division of the smaller by the larger part, t / (1 + 0.28 t t), then the right eighth of the circle. Not exact.
- **C** `liquiddsp-042`: the imaginary part of the product is taken as the angle. Not if the strength of the signal changes and the error must not change with it. Not if angles can be large (above about 0.2 radians) and their size matters.
- **D** `liquiddsp-042`: the imaginary part divided by the length of the product. Not if angles can be large (above about 0.2 radians) and their size matters.

## Go straight to

- use: a list of samples, all of them at hand: **C** (`liquiddsp-042`). Gain over A 31-82x, B 1.18-7.4x, D 0.98-3.2x.
  - If the strength of the signal changes and the error must not change with it: **D** (`liquiddsp-042`). Gain over A 16-51x, B 1.20-2.3x.
    - If angles can be large (above about 0.2 radians) and their size matters: **B** (`astcenc-045`). Gain over A 8.6-39x.
      - If the result must be exact: **A**.
- use: a loop in which each error turns the next reference: **C** (`liquiddsp-042`). Gain over A 2.1-2.2x, B 2.0-2.2x, D 1.70-1.73x.
  - If the strength of the signal changes and the error must not change with it: **D** (`liquiddsp-042`). Gain over A 1.24-1.27x, B 1.17-1.29x.
    - If angles can be large (above about 0.2 radians) and their size matters: **A**. Gain over B 0.94-1.04x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `angle-of-two-floats` if the angle itself is the result, for any direction.
- C and D fall again beyond a quarter turn; only their sign stays right. A loop still settles with them, more slowly from a large error.
- In a loop C grows with the strength of the signal: set the gain of the loop for the strongest one.
- Not exactly the same result: within 0.006 radians for B at any angle, and within 0.0014 radians for C and D while the angle is below 0.2 radians and, for C, both numbers have length one.
