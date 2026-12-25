# Arc sine of array

Problem: Compute the arc sine of many floats between -1 and 1.

Search words: asin, square root, trigonometry

## Versions

- **A**: a call of the library for each number
- **B**: two formulas, below and above 0.5, with a branch for each number. Not exact.
- **C** `ffmpeg-075`: 8 lanes compute both formulas, a blend picks one; the sign is found by a compare with 0 and put back by a subtraction. Needs AVX2. Not exact.
- **D** `ffmpeg-075` + `ffmpeg-115`: the same, but the sign is moved as a bit. Needs AVX2. Not exact.
- **E** `box2d-030`: one test for all 8 lanes: if they agree, only one formula is computed, else both. Needs AVX2. Not exact.
- **F** `kfr-019`: one polynomial for all lanes, whose coefficients are picked lane by lane. Needs AVX2. Not exact.
- **G** `volk-050`: numbers above 0.5 are turned into a half angle below 0.5, then one formula serves all. Needs AVX2. Not exact.
- **H** `speexdsp-029`: one long polynomial times a root for the whole range. Not if small results must be right in their last digits too. Needs AVX2. Not exact.

## Go straight to

- shape: numbers from the whole range: **H** (`speexdsp-029`). Gain over A 42-45x, B 32-34x, C 1.46-1.50x, D 1.17-1.42x, E 1.19-1.55x, F 1.18-1.38x, G 1.14-1.27x.
  - If small results must be right in their last digits too: **G** (`volk-050`). Gain over A 35-37x, B 27-28x, C 1.17-1.28x, D 1.02-1.12x, E 1.04-1.22x, F 1.03-1.08x.
    - On a processor without AVX2: **B**. Gain over A 1.31x.
      - If the result must be exact: **A**.
- shape: all numbers, or nearly all, below 0.5: **E** (`box2d-030`). Gain over A 29-46x, B 5.1-7.6x, C 1.58-2.7x, D 1.29-2.2x, F 1.37-2.1x, G 1.29-2.4x, H 1.09-1.85x.
  - On a processor without AVX2: **B**. Gain over A 5.9-6.8x.
    - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Numbers outside -1 to 1 must give "not a number": test your version with 1, -1, -0 and 1.0001.
- The versions with lanes as measured leave out what remains after the last 8 numbers: treat it apart.
- B was measured with fused multiply-add. Without that instruction write a multiplication and an addition, or each step becomes a call.
- Not exactly the same result: within a few units in the last place; H is as good only in absolute error.
