# Operand computed again or stored

Problem: An operand such as sqrt(a) / b is read several times in a larger expression; work it out at each read, or once into memory. It has no side effects.

Search words: cost model, temporary, expression template

## Versions

- **A**: the operand is worked out again for each read
- **B**: the operand is worked out once into a block of memory that is kept for this
- **C** `eigen-030`: the costs decide: number of reads times the price of the operand, against working it out once, writing and reading
- **D**: the operand is worked out for 256 items at a time, and all reads of these items follow. Not if the reads stand in different loops that cannot be joined.

## Go straight to

- use: the operand is read once: **A**. Gain over B 0.79-1.83x, C 0.99-1.03x, D 0.81-2.6x. Slower than B in "exponential, 1000 items, 1 reads" (compiled with AVX-512), D in "exponential, 1000 items, 1 reads" (compiled with AVX-512).
- use: the operand is read twice or more; shape: one addition or something as cheap; size: the data fit into the first cache: **A**. Gain over B 0.82-1.42x, C 1.00-1.03x, D 0.95-1.90x. Slower than B in "addition, 1000 items, 64 reads" (compiled with AVX-512).
- use: the operand is read two to four times; shape: one addition or something as cheap; size: the data are larger than the first cache: **D**. Gain over A 1.09-1.63x, B 1.18-1.46x, C 1.10-1.65x.
  - If the reads stand in different loops that cannot be joined: **A**. Gain over B 0.83-1.14x, C 0.98-1.01x. Slower than B in "addition, 100000 items, 4 reads" (compiled for plain x86-64).
- use: the operand is read twice or more; shape: a root, a division, an exponential or dearer: **B**. Gain over A 1.44-33x, C 1.00x, D 0.88-1.24x. Slower than D in "root and division, 100000 items, 4 reads" (compiled with AVX-512).
- Anything else: **C** (`eigen-030`), the best over all measured cases without special needs. Gain over A 0.97-33x.

## Notes

- See the path `chain-of-array-operations` if each intermediate result is read once.
- C chooses A or B by itself; take it if number and price of the reads are known only to a library or a template.
- Keep the memory of B. Taking it anew for each expression can cost more than the work it saves.
- If the first result is written over an input of the operand, A reads changed values at the next read; B does not.
