# Loop with a count from data

Problem: Each lane loads up to 16 scores into a small local array and moves the four best to the front; the count is known only at run time.

Search words: unroll, top-k, mixture of experts, dynamic indexing

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the loops run to the count, and the best score is read from the array through its index
- **B** `duckstation-111`: the loops run to 16, with a test in each step whether the place is used
- **C** `ggmlvk-051`: the loops run to 16, and unused places hold a very small number
- **D** `ggmlvk-051`: the same, and the best score so far stays in a variable, so that the array is not read through its index
- **E**: the loops run to the count, and the best score so far stays in a variable
- **F** `highway-063`: a pipeline for each count, in which it is a constant. Not if the count is not known when the pipeline is built, or differs between lanes.
- **G** `highway-063`: the same, and the best score so far stays in a variable. Not if the count is not known when the pipeline is built, or differs between lanes.

## Go straight to

- size: 16 scores, all places of the array: **D** (`ggmlvk-051`). Gain over A 3.4x, B 4.1x, C 2.4x, E 2.3x, F 2.4x, G 1.00x.
- size: 4 to 12 scores, the same count for all lanes: **G** (`highway-063`). Gain over A 1.93-3.3x, B 2.2-3.3x, C 3.0-3.5x, D 1.14-1.46x, E 1.80-2.4x, F 1.16-2.6x.
  - If the count is not known when the pipeline is built, or differs between lanes: **D** (`ggmlvk-051`). Gain over A 1.32-2.9x, B 1.48-2.9x, C 2.4-2.7x, E 1.24-2.1x.
- size: a count of its own for each lane, from 4 to 16: **D** (`ggmlvk-051`). Gain over A 4.1x, B 2.9x, C 2.7x, E 2.4x.
- Anything else: **D** (`ggmlvk-051`), the best over all measured cases without special needs. Gain over A 1.32-4.1x.

## Notes

- The very small number must be below every real score. Minus infinity is not safe in every shader.
- The fewer places are used, the more the fixed loop wastes.
