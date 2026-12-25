# Pairs copied right after writing

Problem: Two halves are stored one after the other, and shortly afterwards the pair is copied.

Search words: store forwarding, memcpy, stall

## Versions

- **A**: one load over both halves
- **B** `simdjson-050`: two loads, each as wide as the store that wrote it
- **C** `simdjson-050`: the halves are joined in a register and stored once, then one load. Not if the code that writes cannot be changed.
- **D** `eigen-054`: the halves are taken from the registers, not from memory. Not if the code that copies does not have the halves in registers.

## Go straight to

- order: copied at once or after up to about 8 other stores: **D** (`eigen-054`). Gain over A 3.9-9.7x, B 1.01-1.73x, C 0.70-7.5x. Slower than C in "halves of 8 bytes, nobody waits, 0 stores between" (compiled with AVX-512).
  - If the code that copies does not have the halves in registers: **B** (`simdjson-050`). Gain over A 2.4-7.4x, C 0.54-5.7x. Slower than C in "halves of 8 bytes, nobody waits, 0 stores between" (compiled for plain x86-64).
- order: copied after about 32 other stores or more: **A**. Gain over B 0.82-1.04x, C 0.82-1.01x, D 0.80-1.30x. Slower than B in "halves of 8 bytes, waited for, 32 stores between" (compiled with AVX-512), C in "halves of 8 bytes, waited for, 32 stores between" (compiled with AVX-512), D in "halves of 8 bytes, waited for, 32 stores between" (compiled with AVX-512).
- order: written long ago: **A**. Gain over B 1.64-1.81x.
- Anything else: **B** (`simdjson-050`), the best over all measured cases without special needs. Gain over A 0.55-7.4x. Slower than A in "halves of 4 bytes, written long ago" (compiled for plain x86-64).

## Notes

- See the path `start-values-of-small-fields` if the fields get the same start values in every record.
- The same happens when four short stores lie under one load, or when a short store changes a part of a word that was just stored whole. For four stores of 4 bytes one joined store was clearly faster than loading the parts. Loading the whole only after some dozens of other stores also avoided the wait.
