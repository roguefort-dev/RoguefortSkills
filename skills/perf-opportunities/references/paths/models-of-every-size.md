# Models of every size

Problem: Predictors with 1, 2, 3 ... up to n coefficients are all wanted, each with its error.

Search words: levinson, lpc, autocorrelation, linear prediction, recursion

## Versions

- **A**: the step-by-step solver runs from the beginning for each size
- **B** `flac-057`: one run up to the largest size; the coefficients of each step are copied into one array
- **C** `flac-057`: one run up to the largest size; each step makes a new list

## Go straight to

- size: any: **B** (`flac-057`). Gain over A 1.74-13x, C 8.2-24x.

## Notes

- See the path `one-model-size-chosen-by-its-error` if only the best size is wanted.
