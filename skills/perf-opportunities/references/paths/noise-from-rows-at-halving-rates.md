# Noise from rows at halving rates

Problem: Make pink noise: the sum of several rows of random numbers, in which each row changes half as often as the one before.

Search words: voss, trailing zeros, 1/f

## Versions

- **A**: all rows are added up for each sample
- **B** `sqlite-050`: a running total; the old value of the changed row is taken off and the new one is added
- **C** `duckdb-015`: for each row the sum of all rows above it is kept, so one addition gives the total
- **D**: the sum of the upper rows is worked out once for 16 samples, and the lower rows follow a fixed scheme. Not if the samples are not made in blocks of 16, or there are fewer than five rows.
- **E** `sqlite-050` + `kfr-004`: rows of floats with a running total, which is added up anew every few thousand samples. Not exact.

## Go straight to

- size: any: **B** (`sqlite-050`). Gain over A 4.5-5.3x, C 1.13-1.19x, D 1.02-1.04x, E 0.91-1.02x.

## Notes

- See the path `total-over-a-long-moving-window` if the sum is over the last values of a list.
- B is exact only with whole numbers. With floats the total drifts away, so it needs the fresh start of E. C and D do not drift, but with floats they round in another way than A.
