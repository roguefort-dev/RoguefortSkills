# Effort for each pixel of an average

Problem: Average random samples for every pixel of a picture until the noise is low enough.

Search words: monte carlo, adaptive sampling, variance, path tracing

## Versions

- **A**: the same large number of samples for every pixel
- **B**: the same smaller number of samples for every pixel. Not if the error must stay that of the full number of samples.
- **C** `cycles-016`: a second sum takes every other sample; a pixel stops when both averages agree. Not if the error must stay that of the full number of samples.
- **D** `cycles-016`: the same with a stricter limit. Not if the error must stay that of the full number of samples.
- **E** `cycles-016`: the same, but a pixel goes on while one of its neighbours is not ready
- **F**: a running variance for each pixel; it stops when the error worked out from it is below a limit. Not if the error must stay that of the full number of samples.
- **G** `ffx-007`: a few samples for every pixel, then the rest of a fixed number goes to the tiles with the widest range of values. Not if the error must stay that of the full number of samples.

## Go straight to

- size: any: **C** (`cycles-016`). Gain over A 5.1-5.4x, B 1.27-1.35x, D 1.99-2.0x, E 1.89-2.1x, F 1.12-1.28x, G 1.29-1.34x.
  - If the error must stay that of the full number of samples: **E** (`cycles-016`). Gain over A 2.5-2.8x.

## Notes

- A test on the same samples that make the average stops too early where rare samples are very bright; such pixels end too dark.
- The tests take the root of the mean, so a sample must not be negative.
- Not exactly the same result: within the noise of the average: E ends with a little more error than A, the versions with a condition with clearly more.
