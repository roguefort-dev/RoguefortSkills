# Filter answer to shifted inputs

Problem: Send the past signal from each of many delays on through a recursive filter that starts at rest, and compare each answer with a wanted signal.

Search words: convolution, correlation, codebook, celp, impulse response

## Versions

- **A**: the filter runs anew for every delay
- **B** `speexdsp-001`: the filter runs once on a single impulse; each answer is a sum of shifted copies of that response
- **C** `speexdsp-002`: each answer is made from the one for the delay before: shifted by a sample, plus the new sample times the response
- **D** `speexdsp-009`: the same with only the first half of the response. Not exact.

## Go straight to

- size: any: **C** (`speexdsp-002`). Gain over A 3.0-24x, B 2.2-26x, D 0.95-1.08x.

## Notes

- C needs the delays in order. A full run every 64 delays keeps the rounding errors small.
- With 40 samples D chose another delay in 2 to 14% of the searches, with 160 samples in none.
- Not exactly the same result: within 1% of the largest energy; D can choose another delay.
