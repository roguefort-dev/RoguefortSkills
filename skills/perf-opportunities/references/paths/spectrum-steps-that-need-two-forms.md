# Spectrum steps that need two forms

Problem: Apply a chain of steps to a spectrum. Some change only the size of each value and leave its angle, others multiply by a complex number.

Search words: magnitude, phase vocoder, polar, complex multiply, sincos

## Versions

- **A**: each step on sizes turns the spectrum into size and angle and back into real and imaginary parts
- **B** `dolphin-197`: a mark says which of the two forms the spectrum has now; it is turned only if the next step needs the other form
- **C** `dolphin-134` + `dolphin-197`: all steps on sizes are done first, in one group, then all complex factors. Not if a complex factor can have another size than 1.
- **D**: the form is never changed: the size comes from a square root, and both parts are multiplied by new size divided by old size

## Go straight to

- size: any: **D**. Gain over A 23-65x, B 8.5-68x, C 5.4-54x.

## Notes

- In D a value of size 0 has no angle and stays 0. A step that makes something out of 0 needs a rule for it.
- D works if the step keeps the angle. A step that changes the angle itself needs the other form; then take B.
- The square of a very large or very small 32-bit float overflows or becomes 0. Scale such spectra first.
- The change of the form calls the functions for angle, sine and cosine once for each value. With vector forms of these functions the gains are smaller.
- Not exactly the same result: within rounding.
