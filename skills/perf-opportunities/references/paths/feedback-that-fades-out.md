# Feedback that fades out

Problem: Run a feedback loop (output = input + factor * last output) whose sound fades out towards zero.

Search words: denormal, flush to zero, iir, reverb, subnormal

## Versions

- **A**: the plain loop
- **B**: a tiny number is added to the sum in the loop
- **C** `opus-074`: a tiny number is added to the input
- **D**: each result is tested, and set to zero if it is too small for the normal number format
- **E**: after each call the kept value is set to zero if it is tiny
- **F** `supercollider-049`: after each call the kept value is set to zero unless its size is between 1e-15 and 1e15
- **G** `kfr-023`: the processor is told before each call to take tiny numbers as zero, and set back after it
- **H** `kfr-023`: the processor is told once, before all calls

## Go straight to

- shape: the sound stays loud, or fades out fast: **A**. Gain over B 1.49-1.50x, C 1.00x, D 1.65-2.0x, E 0.96-1.00x, F 1.00-1.04x, G 1.00x, H 1.00x.
- shape: the kept value stays below the normal number format for long; size: thousands of samples in a call: **H** (`kfr-023`). Gain over A 1.21-1.28x, B 1.50-1.51x, C 1.00-1.01x, D 1.67-2.0x, E 1.21-1.29x, F 1.21-1.28x, G 1.00x.
- shape: the kept value stays below the normal number format for long; size: 64 samples in a call: **E**. Gain over A 1.56-1.70x, B 1.86-2.0x, C 1.25-1.38x, D 2.2-2.5x, F 1.31-1.43x, G 1.24-1.38x, H 1.24-1.37x.
- use: one invalid input must not spoil all later output (fewest outputs): **F** (`supercollider-049`). Gain over A 21-2689x, E 21-2689x, G 21-2689x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.99-1.70x.

## Notes

- Processors differ much in what these tiny numbers cost. On this one they cost little; where they are dear, all versions except A gain more.
- B and C shift the kept value by the tiny number divided by (1 - factor): not for factors very close to 1.
- The setting of the processor belongs to the thread: G and H must set it back before other code runs that needs exact tiny numbers.
- Write the test in E and F as a branch that stores zero, not as a choice between two values: then a short call need not wait for the one before. F as a branch is as fast as E in calls of 64, and also clears invalid numbers.
- Not exactly the same result: within about 1e-10 of full scale; after an invalid number (NaN, infinity) or a value above 1e15 F starts again from zero, the others go on with it.
