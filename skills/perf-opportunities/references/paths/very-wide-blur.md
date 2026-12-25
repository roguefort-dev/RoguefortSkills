# Very wide blur

Problem: Smooth a row of 4,096 bytes with a bell curve of a given width (sigma), however wide.

Search words: gaussian blur, recursive filter, box blur, separable, iir

## Versions

- **A**: each output is the sum over a window of 6 sigma + 1 inputs, each times its weight
- **B** `x264-017`: the same, but with a sigma below 0.2 the input is copied
- **C** `skia-012`: the row is halved, two values averaged into one, until sigma is 8 or less; then as in A, and the result is scaled up again step by step. Not exact.
- **D** `skia-012`: the same, halved until sigma is 3 or less. Not exact.
- **E** `kfr-004`: three running sums, one after the other: the new value is added and the one that leaves the window subtracted; tests in the loop ask whether each of them lies in the row. Not exact.
- **F** `kfr-004` + `dav1d-025`: the same running sums, with a loop of its own for the start, the middle and the end. Not exact.

## Go straight to

- size: sigma 0.1: **B** (`x264-017`). Gain over A 87-98x, C 86-96x, D 86-96x, E 1.01-1.05x, F 0.99-1.06x.
- size: sigma 2: **A**. Gain over B 0.99-1.00x, C 0.99-1.00x, D 0.99-1.00x, E 1.75-2.1x, F 1.59-1.88x.
- size: sigma 10 to 250: **D** (`skia-012`). Gain over A 1.55-40x, B 1.55-40x, C 1.03-1.21x, E 1.12-1.37x, F 0.99-1.24x.
  - If the result must be exact: **A**. Gain over B 1.00-1.01x.
- Anything else: **B** (`x264-017`), the best over all measured cases without special needs. Gain over A 0.99-98x.

## Notes

- See the path `blur-both-ways` if a picture is smoothed along its lines and its columns.
- Largest error in steps of 255, for smooth rows with edges and for noise. With sigma 10 to 250: A 0.5, C 0.7 to 2.0, D 1.9 to 4.5, E and F 2.0 to 5.7. With sigma 2, E and F are off by 11 to 18, C and D do the same as A.
- C took 1.03 to 1.22 times as long as D and has 0.2 to 0.6 of its largest error: take it if D is too coarse.
- Bytes outside the row count as zero here. The running sums are whole numbers, so nothing drifts; with real numbers they must be made anew from time to time.
- Not exactly the same result: within the errors that the notes give.
