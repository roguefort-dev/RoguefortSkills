# Transform split into steps

Problem: Choose how a transform of 2^n items is cut into steps of 1 to 6 levels, by timing on the machine where it will run.

Search words: planner, radix, codelet, fftw, benchmark

## Versions

- **A** `fftw-001`: every possible plan is timed as a whole
- **B** `fftw-001` + `meshopt-031`: every possible plan is timed, but on a few rows only
- **C** `fftw-009`: each step is timed alone; for each number of levels that are left the best rest is kept
- **D** `fftw-009` + `meshopt-031`: the same, timed on a few rows only
- **E** `fftw-009`: the cheapest beginning so far is made one step longer; every beginning is timed as a whole
- **F** `fftw-009` + `fftw-001`: the same, but it goes on until eight complete plans are found, and these are timed once more
- **G** `fftw-009` + `fftw-001` + `meshopt-031`: the same, timed on a few rows only
- **H**: nothing is timed: steps of 3 levels. Not if a plan that takes a quarter to a third longer than the best is not good enough.

## Go straight to

- use: the time for choosing counts, as for a plan that runs a few times (fewest runs of the best plan): **H**.
  - If a plan that takes a quarter to a third longer than the best is not good enough: **D** (`fftw-009` + `meshopt-031`). Gain over A 837-2214959x, B 13-34600x, C 64x, E 121-208x, F 761-1732x, G 12-27x.
- use: the plan runs very often, so its own speed counts (fewest percent): **F** (`fftw-009` + `fftw-001`). Gain over A 2.6-13x, B 7.3-18x, C 5.2-13x, D 6.1-22x, E 3.5-12x, G 2.9-7.5x, H 144-627x.

## Notes

- See the path `order-of-the-steps-of-a-transform` if the size of the steps is given and only their order is open.
- Nothing was timed: this is a counted model. Assumed: the time of a step depends on its size, on the levels done before it (0.8 to 1.3 times) and on the step before it (up to 20% more); a timing is off by up to 3%, or up to 6% on a few rows.
- The few rows were 16 of 1,024. The table of times for D must come from the same mix of threads and memory as the real run.
- D came within 0.8 to 2.2% of the best plan, F within 0.04 to 0.2%.
- Store the chosen plan with the name of the processor, and choose anew on another one.
- Not exactly the same result: within how close the chosen plan comes to the fastest one.
