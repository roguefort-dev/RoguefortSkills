# Constant graphs in an interpreter

Problem: Interpret one of many small programs for each point, when some of the programs give the same number for every point.

Search words: shader, uniform, sdf

## Versions

- **A**: the inputs of the point are made and the program runs, also if it only returns a number
- **B** `envoy-083`: a program that folds to one number is stored as this number; a test of it comes before the inputs are made

## Go straight to

- rate: none of the programs is constant: **A**. Gain over B 0.99x.
- rate: half of the programs or more are constant: **B** (`envoy-083`). Gain over A 1.22-17x.
- Anything else: **B** (`envoy-083`), the best over all measured cases without special needs. Gain over A 1.01-17x.

## Notes

- See the path `shader-graph-on-a-small-interpreter` for programs that depend on the point.
- The number may be stored only if nothing else decides the result, such as a setting that can change.
