# Attention with stored scores

Problem: An attention layer compares every query with every key, turns the scores of a query into weights that add up to one, and adds the values with these weights.

Search words: softmax, transformer, qkv

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: three dispatches: all scores go to a buffer, then the weights, then the weighted sum. Takes more memory.
- **B**: the same, but in the last dispatch a group works on a single query. Takes more memory.
- **C** `mgba-124`: two dispatches: the first makes scores and weights at once and stores the weights, the second adds the values. Takes more memory.
- **D** `mgba-124`: the same, but in the second dispatch a group works on a single query. Takes more memory.
- **E** `ncnnvk-038` + `ggmlvk-004`: one dispatch, nothing is stored: the group keeps the largest score so far and rescales the sum when a block of keys raises it
- **F** `ncnnvk-038` + `ggmlvk-004`: the same, but every lane keeps a largest score and a sum of its own, joined at the end
- **G** `ncnnvk-038`: one dispatch: the scores of one query stay in shared memory

## Go straight to

- size: any: **C** (`mgba-124`). Gain over A 1.56-1.76x, B 2.7x, D 1.97-2.0x, E 1.74-2.3x, F 1.77-2.4x, G 1.59-1.80x.
  - If memory is tight: **G** (`ncnnvk-038`). Gain over E 1.08-1.46x, F 1.09-1.52x.

## Notes

- The buffer of A to D has one number for each head, query and key, so it grows with the square of the length.
- Not exactly the same result: within rounding.
