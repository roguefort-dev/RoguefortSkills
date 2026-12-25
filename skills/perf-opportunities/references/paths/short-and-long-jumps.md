# Short and long jumps

Problem: Write machine code in which a jump has a short form with a small reach and a long form, and every jump must reach its target.

Search words: branch relaxation, assembler, jump encoding, fixpoint

## Versions

- **A**: all jumps begin short; the code is laid out, those that do not reach become long, and this repeats until all fit
- **B** `wasmtime-011`: one pass that keeps the earliest place at which an open jump runs out of reach; there it writes long jumps to which the short ones lead
- **C** `wasmtime-011`: the same, but the open jumps lie in a heap by their last place, and only the due ones get a long jump
- **D** `mold-024`: one pass that takes every target without a place as far; at the end the jumps that turned out near are made short, once
- **E**: every jump is long. Not if the code must be as small as possible.

## Go straight to

- size: 30 or 1,000 blocks; shape: targets close by, or 1 in 20 anywhere: **E**. Gain over A 1.22-1.56x, B 1.45-1.71x, C 1.17-1.73x, D 1.53-1.69x.
  - If the code must be as small as possible: **A**. Gain over B 1.08-1.28x, C 0.96-1.30x, D 1.04-1.38x.
- size: 40,000 blocks; shape: targets close by, or 1 in 20 anywhere: **E**. Gain over A 2.1-2.3x, B 1.69-1.71x, C 1.74-1.75x, D 1.57-1.63x.
  - If the code must be as small as possible: **D** (`mold-024`). Gain over A 1.35-1.39x, B 1.04-1.09x, C 1.08-1.11x.
- size: 1,000 blocks or more; shape: half of the targets lie anywhere: **E**. Gain over A 2.3-3.0x, B 1.77-1.79x, C 1.78-1.83x, D 1.96-2.0x.
  - If the code must be as small as possible: **B** (`wasmtime-011`). Gain over A 1.26-1.67x, C 0.99-1.03x, D 1.09-1.13x.
- use: the length of the code counts (fewest bytes for each block): **A**. Gain over B 1.00-1.02x, C 1.00-1.02x, D 1.00x, E 1.05-1.15x.
- Anything else: **C** (`wasmtime-011`), the best over all measured cases without special needs. Gain over A 0.77-1.62x. Slower than A in "1000 blocks, targets close by, per block" (compiled for plain x86-64).

## Notes

- See the path `jumps-to-the-next-block` to leave out jumps that lead to the very next place.
- In B and C a jump that was led over a second one costs an extra jump each time it runs. This was not timed; nor was the longer code of E.
- Measured with a short reach of 2,000 bytes and jumps of 2 and 6 bytes. With a much smaller reach, as the 127 bytes of the short jump on x86, more jumps are long; that was not measured.
- Not exactly the same result: within the length of the code: every jump reaches its target, but the bytes differ.
