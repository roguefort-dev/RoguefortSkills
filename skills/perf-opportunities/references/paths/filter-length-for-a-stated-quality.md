# Filter length for a stated quality

Problem: Design a low-pass filter that keeps a stated damping with as few weights as possible, because each weight costs time at each output.

Search words: fir, kaiser, half-band, stopband, resampler

## Versions

- **A**: a window of one shape that fits the strictest target; the filter gets longer until it reaches the damping
- **B** `liquiddsp-018`: the shape of the window comes from a formula for the stated damping; then longer until it fits
- **C** `r8brain-004`: for each length 80 shapes are tried, and the first length that fits is kept in the source. Not if damping and band edges are only known while the program runs.
- **D** `r8brain-004`: the same with two shape values. Not if damping and band edges are only known while the program runs.
- **E** `r8brain-004`: the weights come from an iterative exchange (Parks-McClellan) that ran while the program was built. Not if damping and band edges are only known while the program runs.

## Go straight to

- size: any: **E** (`r8brain-004`). Gain over A 1.20-2.3x, B 1.03-1.41x, C 1.03-1.14x, D 1.04-1.14x.
  - If damping and band edges are only known while the program runs: **B** (`liquiddsp-018`). Gain over A 1.10-2.1x.

## Notes

- All were tested on a grid of frequencies, not only taken from the formula. Do the same.
- Not exactly the same result: within the stated damping: all filters keep the same limits, but their outputs are not equal.
