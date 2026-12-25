# Levels over several window lengths

Problem: Give the mean energy of the last samples for several window lengths, again and again at a fixed distance (a level meter).

Search words: moving average, rms, loudness, sliding window

## Versions

- **A**: for each reading the squares of all samples of each window are added up again
- **B** `kfr-005`: one sum for each step is kept in a ring; a window is the sum of its entries
- **C** `brotli-017` + `kfr-005`: the ring holds running sums over the steps; a window is one subtraction
- **D**: the energy of the new step is added to each window, and that of the oldest step, worked out again from the samples, is taken away

## Go straight to

- size: any: **C** (`brotli-017` + `kfr-005`). Gain over A 1.75-333x, B 1.00-4.5x, D 1.52-8.9x.

## Notes

- See the path `total-over-a-long-moving-window` if the window moves by one value at a time.
- B and C know only windows that are whole steps long.
- The running sums of C grow for ever and lose digits; keep them in 64 bits and start them anew now and then.
- C needs a value that can be taken away again. For the largest value of a window, B still works.
- D has to keep all samples of the longest window.
- One infinite sample or one that is not a number stays in the sums of C and D for good; in A and B it is gone when it leaves the window. Test the samples first, or start the sums anew.
- Not exactly the same result: within rounding.
