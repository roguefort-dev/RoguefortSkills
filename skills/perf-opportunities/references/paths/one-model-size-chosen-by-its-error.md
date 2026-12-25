# One model size chosen by its error

Problem: Of the predictors with 1, 2, 3 ... up to n coefficients, only the one with the best error is wanted.

Search words: lpc, levinson, flac, order selection

## Versions

- **A**: the step-by-step solver runs from the beginning for each size
- **B** `flac-057`: one run up to the largest size; the coefficients of all steps are kept
- **C**: one run up to the largest size; the best model so far is copied
- **D** `duckdb-068`: one run gives only the errors; the solver then runs once more up to the chosen size

## Go straight to

- size: any: **C**. Gain over A 1.32-9.8x, B 1.04-1.18x, D 0.77-1.47x. Slower than D in "one size up to 4 chosen by its error: ns per block" (compiled for plain x86-64).

## Notes

- See the path `models-of-every-size` if all sizes are wanted.
