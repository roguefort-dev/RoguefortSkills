# Weighted sums over a window that is often silent

Problem: Some weighted sums over the last W samples follow each new sample by its difference to the oldest one, also while the whole window is silent.

Search words: silence, running sum, sliding window, drift, audio

## Versions

- **A**: every sample changes all sums
- **B**: nothing is done if the new and the oldest sample are equal
- **C** `csound-016`: the samples in the window that are not zero are counted; at zero the sums are cleared once and nothing is done
- **D** `csound-016`: as C, equal samples are asked for first and the count has no branch
- **E**: the samples since the last sound are counted; as many as the window is long: the sums are cleared once and nothing is done
- **F** `mgba-080`: as E, asked once for each block of samples. Not if the sums are needed after every single sample.
- **G** `ppsspp-086`: the differences of a whole block are worked out first; the sums are left alone where they are zero. Not if the sums are needed after every single sample.

## Go straight to

- hits: never silent: **A**. Gain over B 0.87-1.56x, C 1.00-1.52x, D 1.00-1.54x, E 1.00-1.55x, F 0.87-1.16x, G 0.97-2.8x. Slower than B in "128 sums, steps" (compiled with AVX-512), F in "128 sums, steps" (compiled with AVX-512).
- hits: long pauses of exact zeros: **F** (`mgba-080`). Gain over A 2.9-3.8x, B 1.13-1.44x, C 1.43-1.95x, D 1.34-2.6x, E 1.32-1.86x, G 1.00-1.75x.
  - If the sums are needed after every single sample: **B**. Gain over A 2.0-3.4x, C 1.27-1.39x, D 1.11-1.91x, E 1.11-1.36x.
- hits: single samples, else zeros: **G** (`ppsspp-086`). Gain over A 5.7-31x, B 1.14-2.1x, C 2.4-5.2x, D 1.88-3.8x, E 1.88-3.3x, F 2.8-16x.
  - If the sums are needed after every single sample: **B**. Gain over A 4.7-15x, C 2.1-2.4x, D 1.64-1.80x, E 1.53-1.64x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.64-15x. Slower than A in "128 sums, never silent" (compiled with AVX-512).

## Notes

- See the path `voices-that-fade-after-their-release` if whole sources fall silent after their release.
- Only exact zeros count as silence. In A, B and G rounding errors collect for ever, in the others until the next silence; add the sums anew from time to time. A NaN or infinity stays in the sums in the same way.
- G takes the differences of a block at once: the window must be a whole number of blocks.
- Not exactly the same result: within rounding: A, B and G keep a small rest in the sums after a silence, the others set them to zero.
