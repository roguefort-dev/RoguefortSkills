# Prediction weighted by nearby errors

Problem: Mix four guesses for each sample with weights that come from the errors of these guesses at five neighbours.

Search words: weighted average, jpeg xl, reciprocal, predictor

## Versions

- **A**: five error records are read and added for each sample; the weights and the mean need five divisions
- **B** `mgba-157` + `jpegturbo-041`: the same sums, but reciprocals from two tables replace the divisions
- **C** `highway-048`: the divisions are done in 32-bit floats
- **D** `ffmpeg-030`: each error is also added to one record of the line above, so only three records are read
- **E** `ffmpeg-030`: each error is added to the sums of all samples that will need it, so one record is read
- **F** `ffmpeg-030` + `mgba-157`: one record as in version D, with the tables
- **G** `ffmpeg-030` + `mgba-157`: the same, with the four errors side by side in a vector register
- **H** `ffmpeg-030` + `mgba-157`: the sums for all later samples, with the tables

## Go straight to

- shape: four guesses with errors at five neighbours:
  - Compiled for plain x86-64: **H** (`ffmpeg-030` + `mgba-157`). Gain over A 1.28-1.40x, B 1.11-1.30x, C 2.2x, D 1.15-1.31x, E 1.13-1.18x, F 1.00-1.29x, G 1.02-1.32x.
  - Compiled with AVX-512 allowed: **B** (`mgba-157` + `jpegturbo-041`). Gain over A 1.41-1.57x, C 1.80-1.84x, D 1.47-1.62x, E 2.2-2.4x, F 1.00-1.01x, G 1.04-1.05x, H 1.71-1.80x.

## Notes

- See the path `divide-by-one-run-time-number` if all divisions have the same divisor.
- The tables and the float divisions give the same results only while the sum of the products is below 2^20 and the sum of the weights below 128. Test your own range, all pairs if possible.
- Why the sums for all later samples lose where the compiler may use AVX-512 is not known; measure both on your processor.
