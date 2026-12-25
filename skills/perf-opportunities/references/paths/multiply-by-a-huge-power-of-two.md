# Multiply by a huge power of two

Problem: Multiply 64-bit floats by 2^e, where 2^e alone may be out of range although the result is not.

Search words: ldexp, scalbn, exponent, denormal

## Versions

- **A**: four multiplications in a row, each by a part of the power
- **B** `eigen-064`: one multiplication by one part, one by the product of the three others
- **C**: the function of the library for whole powers, called for both halves of the exponent, then two multiplications
- **D**: one factor if the power is in range, else the four multiplications
- **E**: two factors with half of the exponent each
- **F** `ffmpeg-120`: the exponent is added to the exponent bits of the number. Not if the number or the result may be zero, infinite, not a number, or too small to be normal.

## Go straight to

- use: a list of numbers: **F** (`ffmpeg-120`). Gain over A 0.95-4.1x, B 0.96-4.0x, C 71-264x, D 1.27-14x, E 0.94-2.3x.
  - If the number or the result may be zero, infinite, not a number, or too small to be normal: **E**. Gain over A 0.98-1.77x, B 1.00-1.75x, C 57-146x, D 1.35-9.9x.
- use: each result feeds the next one: **F** (`ffmpeg-120`). Gain over A 22-51x, B 17-38x, C 122-412x, D 5.6-18x, E 11-25x.
  - If the number or the result may be zero, infinite, not a number, or too small to be normal: **D**. Gain over A 2.9-4.0x, B 2.2-3.0x, C 22-23x, E 1.44-2.0x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.98-2.0x.

## Notes

- Two factors are enough only while half of the exponent stays in range; beyond that use the balanced parts (`eigen-064`).
- A result too small to be normal may be rounded more than once, so its last digit can differ.
