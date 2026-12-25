# Rare events with a random size

Problem: For each sample, let an event of random size happen with a given chance (noise pulses); all other samples are 0.

Search words: geometric distribution, logarithm, poisson

## Versions

- **A**: one random number decides, a second one gives the size; the state of the generator stays behind a pointer
- **B** `kfr-022`: the same, the state is held in local variables until the block ends
- **C** `supercollider-058`: one random number decides; divided by the chance it also gives the size; state behind a pointer
- **D** `supercollider-058` + `kfr-022`: one random number for both, state in local variables
- **E** `supercollider-058`: one random number for both; the decision compares whole numbers, and only an event is converted
- **F** `jemalloc-026`: the number of samples until the next event is drawn with a logarithm; the samples between are filled with 0
- **G** `highway-080` + `supercollider-058`: one random number for both, eight generators side by side, and a mask in place of a branch

## Go straight to

- rate: about 1 event in 5,000 samples: **F** (`jemalloc-026`). Gain over A 9.6-47x, B 11-50x, C 9.4-45x, D 9.5-45x, E 8.1-43x, G 2.3-12x.
- rate: 1 event in 50 samples, up to one in two: **G** (`highway-080` + `supercollider-058`). Gain over A 4.1-24x, B 4.4-24x, C 3.6-6.1x, D 3.6-6.1x, E 3.3-9.1x, F 1.34-41x.
- Anything else: **G** (`highway-080` + `supercollider-058`), the best over all measured cases without special needs. Gain over A 3.6-24x.

## Notes

- The gap to the next event has no meaning for a chance of 0 or 1: test both before.
- Eight generators make 8 samples at a time; for blocks of another length, keep what is left over for the next one. Each generator needs a start of its own.
- One number for both leaves few bits for the size when events are rare: a number of 23 bits and 1 event in 5,000 samples give less than 2,000 different sizes. The version that compares whole numbers of 32 bits has 500 times as many.
- Not exactly the same result: within other random numbers with the same chances.
