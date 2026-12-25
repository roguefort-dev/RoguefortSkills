# Phase brought back into its period

Problem: Add a step to a phase for each sample and bring the phase back into its period.

Search words: oscillator, conditional subtract, phase accumulator, fmod

## Versions

- **A**: the remainder function of the library is called for every step
- **B** `liquiddsp-037` + `ffmpeg-116`: a test: below the period nothing, else one subtraction; the library only if that is not enough
- **C** `liquiddsp-037`: the difference is always computed and one of the two is picked without a branch
- **D**: a loop subtracts the period until the phase fits. Not if a step can be very many periods long.
- **E** `skia-073`: the number of whole turns is found by a conversion to a whole number, and the period times this number is taken off
- **F** `haproxy-053`: the phase is a 32-bit whole number whose range is the period, so that the overflow brings it back. Not exact.

## Go straight to

- use: one phase, each step waits for the one before; rate: steps much smaller than the period: **F** (`haproxy-053`). Gain over A 4.3-4.6x, B 4.0-4.7x, C 9.6-9.9x, D 3.9-5.0x, E 11-12x.
  - If the result must be exact: **A**. Gain over B 0.89-1.04x, C 2.2x, D 0.89-1.09x, E 2.4-2.7x. Slower than B in "one oscillator, small steps" (compiled with AVX-512), D in "one oscillator, small steps" (compiled with AVX-512).
- use: one phase, each step waits for the one before; rate: steps near half a period: **F** (`haproxy-053`). Gain over A 11x, B 5.2-5.6x, C 15x, D 5.1-5.5x, E 11-12x.
  - If the result must be exact: **B** (`liquiddsp-037` + `ffmpeg-116`). Gain over A 2.0-2.1x, C 2.7-2.8x, D 0.98-1.00x, E 2.1x.
- use: many phases side by side; rate: steps much smaller than the period: **F** (`haproxy-053`). Gain over A 4.4-5.7x, B 2.3-2.7x, C 4.9-7.2x, D 1.39-3.1x, E 1.91-3.4x.
  - If the result must be exact: **D**. Gain over A 1.81-3.2x, B 0.87-1.66x, C 2.3-3.6x, E 0.94-1.39x. Slower than B in "64 oscillators, small, one in 100 jumps far" (compiled for plain x86-64).
    - If a step can be very many periods long:
      - Compiled for plain x86-64: **B** (`liquiddsp-037` + `ffmpeg-116`). Gain over A 2.1-2.3x, C 2.7-3.0x, E 1.25-1.46x.
      - Compiled with AVX-512 allowed: **E** (`skia-073`). Gain over A 2.3-2.4x, B 1.20-1.31x, C 2.6-2.7x.
- use: many phases side by side; rate: steps near half a period: **F** (`haproxy-053`). Gain over A 7.1-8.6x, B 4.8-5.2x, C 7.8-11x, D 3.8-5.2x, E 1.93-3.4x.
  - If the result must be exact: **E** (`skia-073`). Gain over A 2.5-3.7x, B 1.51-2.5x, C 3.2-4.0x, D 1.52-2.0x.
- Anything else: **B** (`liquiddsp-037` + `ffmpeg-116`), the best over all measured cases without special needs. Gain over A 0.97-2.3x.

## Notes

- See the path `remainders-of-four-floats` if the values are not steps of a phase and can be many periods away.
- See the path `value-brought-back-into-a-range` if values of any kind are brought back into a range with a lower and an upper limit.
- D takes as many rounds as the step has periods, and never ends for an infinite phase or one so large that a subtraction no longer changes it. E needs phases below about two billion periods. Test for infinity and "not a number" before both.
- In F the step is rounded, so the phase drifts slowly; round the step once and keep it, or use 64 bits, if it runs for hours.
- Not exactly the same result: within rounding of the step to a whole number for the version marked as approximate; if the period is no power of two, also within rounding of the product for the version with whole turns, and of the subtractions for the loop if a step is longer than a period.
