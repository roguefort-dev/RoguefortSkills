# Fragments that are soon left

Problem: Decide which hot places of a program run as a compiled fragment, when execution can leave a fragment early.

Search words: trace, side exit, threshold

## Versions

- **A**: a hot place is compiled and the fragment is kept for ever
- **B** `duckstation-091`: the first 50 entries are a trial; if too few steps are done on average, the place is interpreted from then on
- **C** `duckstation-091`: the same, with a new trial after 2,000 entries
- **D** `duckstation-091` + `luajit-118`: after each failed trial the next one needs twice as many entries and a few random ones; after six the place is given up
- **E** `duckstation-091`: a place is given up when its fragment was left in its first third 8 times in a row
- **F**: every place is always interpreted

## Go straight to

- use: a place behaves always alike (fewest interpreted steps): **E** (`duckstation-091`). Gain over A 1.04-1.30x, B 1.00-1.01x, C 1.00-1.03x, D 1.02-1.11x, F 2.5-3.1x.
- use: some places change their behaviour later (fewest interpreted steps): **C** (`duckstation-091`). Gain over A 1.02-1.18x, B 1.02-1.19x, D 1.01-1.07x, E 0.96-1.12x, F 2.2-2.7x.
- use: the first entries of a place are not typical (fewest interpreted steps): **A**. Gain over B 2.1-2.9x, C 1.52-1.92x, D 1.20-1.36x, E 1.91-2.8x, F 1.96-2.9x.

## Notes

- See the path `effort-for-functions-that-get-hot` if the question is when to compile at all.
- Counted model with assumed costs for compiling, entering and leaving. Measure the limits of the trial for your own costs.
