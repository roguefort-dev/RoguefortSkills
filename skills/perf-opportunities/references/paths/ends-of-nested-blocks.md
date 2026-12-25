# Ends of nested blocks

Problem: An interpreter meets the start of a block that is not to be run and has to go to its matching end.

Search words: bytecode, jump target, side table, wasm, opcode

## Versions

- **A**: the code is read on until the matching end
- **B** `simdjson-023`: a table made once has an entry for each place of the code with its end. Takes more memory.
- **C** `simdjson-023`: a pass before the run writes the end into the word that opens the block
- **D** `sqlite-137`: the end is searched at the first use and then written into the opening word
- **E**: a sorted list of pairs of start and end, searched for each block

## Go straight to

- use: blocks are often skipped in code that runs many times:
  - Compiled for plain x86-64: **C** (`simdjson-023`). Gain over A 1.20-4.4x, B 0.86-1.23x, D 1.20-1.58x, E 0.99-1.30x. Slower than B in "2,000 words, short blocks, left often, prepared before" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **D** (`sqlite-137`). Gain over A 1.42-5.8x, B 0.82-1.02x, C 0.99-1.22x, E 0.97-1.09x. Slower than B in "2,000 words, short blocks, left often, prepared before" (compiled with AVX-512).
- use: blocks are rarely skipped in code that runs many times: **E**. Gain over A 1.03-1.87x, B 0.78-1.03x, C 0.85-1.33x, D 0.89-1.94x. Slower than B in "400,000 words, long blocks, left rarely, prepared before" (compiled for plain x86-64), C in "400,000 words, long blocks, left rarely, prepared before" (compiled for plain x86-64), D in "400,000 words, long blocks, left rarely, prepared before" (compiled for plain x86-64).
- use: the code runs once: **A**. Gain over B 0.99-1.68x, C 1.21-1.65x, D 0.89-1.99x, E 1.02-1.55x. Slower than D in "400,000 words, long blocks, left rarely, from the start, run once" (compiled with AVX-512).
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.65-5.4x. Slower than A in "2,000 words, short blocks, left often, from the start, run once" (compiled for plain x86-64).

## Notes

- C and D need code that can be written and has room for a place in the opening word.
- D writes while the code runs. Threads that share the code need an atomic write there.
