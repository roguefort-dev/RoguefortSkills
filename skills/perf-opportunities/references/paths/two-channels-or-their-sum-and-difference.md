# Two channels or their sum and difference

Problem: Code each block of two channels in the smallest of four forms: left and right, or one or two of them replaced by the middle and the side.

Search words: mid/side, stereo, flac, decorrelation, encoder

## Versions

- **A**: each of the four pairs is coded completely, one pair after the other, and the smallest result is copied
- **B** `x264-027`: each of the four parts (left, right, middle, side) is coded completely once; the sizes are added for the four pairs
- **C** `duckdb-068`: only the size of each of the four parts is computed; then the two parts of the best pair are written
- **D** `speexdsp-005`: the sums of the absolute differences of neighbours are compared for the four pairs; only the two parts of the lowest pair are made and coded. Not if the output must be the smallest that the four forms allow.
- **E** `opus-005` + `speexdsp-005`: the same sums, but taken from every 8th pair of samples only. Not if the output must be the smallest that the four forms allow.
- **F** `jolt-017` + `duckdb-068`: in every 4th block the form is chosen as in C; the three blocks after it take the same form. Not if the output must be the smallest that the four forms allow.
- **G** `embree-010` + `duckdb-068`: the size of left and right is computed first; the middle and the side are looked at only if left and right need more than 2.5 bits for a sample. Not if no number of bits is known above which left and right are called too large. Not if the output must be the smallest that the four forms allow.

## Go straight to

- use: blocks of 4,096 pairs of samples: **D** (`speexdsp-005`). Gain over A 3.4-3.7x, B 1.79-2.2x, C 1.32-1.43x, E 0.94-1.02x, F 1.02-1.09x, G 0.88-1.36x. Slower than G in "silence with a little noise: ns per sample of one channel" (compiled for plain x86-64).
  - If the output must be the smallest that the four forms allow: **C** (`duckdb-068`). Gain over A 2.4-2.7x, B 1.25-1.52x.

## Notes

- See the path `middle-and-side-back-to-two-channels` if the block is decoded.
- Size of the output against the smallest form: D and E 0 to 0.2% more in all five kinds of sound; F up to 7.6% more where wide and narrow blocks take turns; G the smallest form everywhere but in near silence, 0.2% more there.
- The limit of 2.5 bits in G is assumed. It has to fit the sound: with quiet blocks G hardly looks at the other forms.
- If only the choice between left and right and middle and side is allowed, compare two sums instead of four: it took the same time as D, and the output was up to 4.5% larger than with all four forms.
- If left and right are fixed from the start, do not make the middle and the side at all (`opus-012`).
- All sizes hold for a coder with five fixed predictors. With another coder compare the choice of D with the exact sizes on your own data first.
- The side needs one bit more than the samples: with samples that use all bits of their type it must be kept in a wider one.
- Not exactly the same result: within the size of the output: A, B and C find the smallest form, the others may miss it; every form can be decoded to the same samples.
