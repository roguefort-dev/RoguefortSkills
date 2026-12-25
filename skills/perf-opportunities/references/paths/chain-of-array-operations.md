# Chain of array operations

Problem: Work out a formula over whole arrays of real numbers, such as x * c * (2n - 1) / n - y + z.

Search words: expression template, temporary, loop fusion, numpy

## Versions

- **A**: each operation is a loop of its own that writes into new memory; the result before is freed at once
- **B**: the same, but all results in between are kept to the end
- **C** `redis-090`: an operation overwrites its operand if nobody else needs it
- **D** `redis-090`: the same, but only from 32,768 items on
- **E** `filament-027`: all constant factors are multiplied first, then one loop with the product; new memory for each operation. Not exact.
- **F** `redis-090` + `filament-027`: constant factors joined, and operands overwritten. Not exact.
- **G** `duckdb-108` + `kfr-012`: all operations for 1,024 items in one block, then the next 1,024
- **H** `sqlite-014`: one loop that works out the whole formula for each item
- **I** `sqlite-014` + `filament-027`: one loop, constant factors joined. Not exact.

## Go straight to

- size: about 10 items: **H** (`sqlite-014`). Gain over A 3.4-4.3x, B 3.5-4.3x, C 1.02-1.48x, D 3.7-4.4x, E 1.97-2.5x, F 1.15-1.18x, G 1.21-1.26x, I 1.01-1.02x.
- size: about 1,000 items: **I** (`sqlite-014` + `filament-027`). Gain over A 3.5-4.3x, B 3.4-4.4x, C 2.4-3.9x, D 3.5-4.4x, E 1.83-2.0x, F 1.41-1.59x, G 2.4-3.7x, H 1.03-2.1x.
  - If the result must be exact: **H** (`sqlite-014`). Gain over A 2.0-3.4x, B 2.1-3.3x, C 1.87-2.3x, D 2.1-3.4x, G 1.78-2.3x.
- size: 30,000 items or more: **H** (`sqlite-014`). Gain over A 4.1-9.1x, B 4.1-11x, C 1.48-2.0x, D 1.53-9.0x, E 2.5-6.4x, F 1.07-1.58x, G 1.35-1.73x, I 0.85-1.08x. Slower than I in "30000 items" (compiled for plain x86-64).
- Anything else: **H** (`sqlite-014`), the best over all measured cases without special needs. Gain over A 2.0-9.1x.

## Notes

- See the path `formula-over-arrays` if the formula has no constants to join, or the output may overlap an input.
- See the path `operand-computed-again-or-stored` if a part of the formula is read more than once.
- One loop (H) must be written or generated for each formula. If the formula is known only at run time, blocks (G) keep the ready operations.
- Joined factors can overflow, or lose small numbers, where the steps one by one do not. For whole numbers with a division they give another result.
- Overwriting needs to know that nobody else holds the operand: a reference count of one, and no pointer to it on the stack.
- One loop gives the same bits as A only if the compiler does not join a multiplication and an addition into one instruction (FMA); GCC does so by default where the processor has it.
- Not exactly the same result: within the last digits: E, F and I join the constant factors first; the others give the same bits.
