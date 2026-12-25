# Quotient between limits

Problem: Divide pairs of floats and keep the quotients that lie between two limits.

Search words: mask, ray

## Versions

- **A**: each pair is divided, then compared; a kept quotient is appended after a branch
- **B** `ffmpeg-117`: the limits are multiplied by the divisor and compared with the numerator; only what passes is divided
- **C** `pcsx2-198`: four divisions in one instruction, four comparisons, and a loop over the mask of those that pass
- **D** `ffmpeg-117` + `pcsx2-198`: four pairs at once: the scaled limits are compared, and the four are divided if one of them passes
- **E** `pcsx2-198` + `volk-045`: four at once: the product with an estimate of the reciprocal, made better by one step, is compared with the limits; those that pass are divided exactly

## Go straight to

- hits: about 1 in 100 passes:
  - Compiled for plain x86-64: **C** (`pcsx2-198`). Gain over A 19-31x, B 17-28x, D 0.95-1.12x, E 1.18-1.42x.
  - Compiled with AVX-512 allowed: **D** (`ffmpeg-117` + `pcsx2-198`). Gain over A 24-40x, B 21-34x, C 1.15-1.22x, E 1.38-1.48x.
- hits: half of the pairs or nearly all pass: **D** (`ffmpeg-117` + `pcsx2-198`). Gain over A 1.25-5.7x, B 1.93-5.1x, C 1.01-1.28x, E 1.24-1.81x.
- Anything else: **C** (`pcsx2-198`), the best over all measured cases without special needs. Gain over A 1.24-34x.

## Notes

- A divisor of zero must be dropped apart, because zero times a limit passes the scaled test. For a negative divisor the sign goes to the numerator first.
- C to E take four pairs at once and need lengths that are multiples of four.
- In B and D a limit times a very large divisor can overflow. In E the estimate fails for divisors near both ends of the range, and their quotients are lost.
- C to E use vectors of 128 bits, which every x86-64 processor has.
- Not exactly the same result: within the rounding of a quotient that lies right at a limit: it may be kept by one version and dropped by another.
