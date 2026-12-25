# Step repeated between two buffers

Problem: Repeat a step that combines block x with a second block and mixes the result into another place, so that each step reads what the last one wrote.

Search words: cbc, element-wise, double buffering, fused, pointer swap

## Versions

- **A**: x is combined with the second block, mixed into y, and y is copied back to x
- **B** `kfr-002`: the combination stands inside the mixing loop; y is copied back to x
- **C** `liquiddsp-051`: the pointers of x and y are exchanged after each step; combining is a loop of its own
- **D** `liquiddsp-051` + `kfr-002`: the pointers are exchanged, and the combination stands inside the mixing loop
- **E** `liquiddsp-051`: two steps in a turn, from x to y and from y to x; combining is a loop of its own
- **F** `liquiddsp-051` + `kfr-002`: two steps in a turn, and the combination stands inside the mixing loop

## Go straight to

- size: blocks of about 64 bytes: **F** (`liquiddsp-051` + `kfr-002`). Gain over A 1.17-1.90x, B 1.00-1.51x, C 1.16-1.57x, D 0.98-1.01x, E 1.17-1.57x.
- size: blocks of 1 to 64 KB: **E** (`liquiddsp-051`). Gain over A 0.99-1.45x, B 0.97-1.53x, C 0.99-1.01x, D 0.95-1.13x, F 0.96-1.12x.
- size: blocks of megabytes, beyond the second cache: **E** (`liquiddsp-051`). Gain over A 1.70-2.1x, B 1.65-2.0x, C 0.99-1.09x, D 0.90-1.07x, F 0.91-1.07x.
- Anything else: **E** (`liquiddsp-051`), the best over all measured cases without special needs. Gain over A 0.99-2.1x.

## Notes

- If the result must end in x, an odd number of steps needs one copy at the end.
- Joining the two loops gained most in blocks of 64 bytes. From 1 KB on it gained little or lost.
- C and E take the same time: exchange the pointers if the number of steps is not known.
