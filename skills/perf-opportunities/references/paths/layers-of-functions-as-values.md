# Layers of functions as values

Problem: Each number of a list goes through three tiny functions, which are passed as values.

Search words: closure, inlining, higher-order, lambda, function call

## Versions

- **A**: the functions are called through pointers
- **B** `kafka-091`: the compiler knows each function at the place of the loop and puts all three into it. Not if the functions are only known when the program runs.

## Go straight to

- size: any: **B** (`kafka-091`). Gain over A 12-56x.
  - If the functions are only known when the program runs: **A**.

## Notes

- See the path `small-helper-in-hot-loop` for one function that is called by name.
- With all instructions switched on the compiler also made lanes of the loop, so the gain is much larger there.
