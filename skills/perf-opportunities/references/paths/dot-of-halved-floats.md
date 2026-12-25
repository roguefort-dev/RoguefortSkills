# Dot of halved floats

Problem: Compute the dot product of two lists of numbers that are the upper 16 bits of 32-bit floats (bfloat16).

Search words: bf16, half precision, widen, neural network

## Versions

- **A**: both lists are widened into new arrays, with sign, exponent and fraction decoded one by one; then multiply and add
- **B** `openblas-042`: new arrays too, but the 16 bits are moved to the upper half of a 32-bit word that is read as a float
- **C** `faiss-068`: blocks of 64 numbers are decoded into arrays on the stack
- **D** `faiss-068` + `openblas-042`: blocks of 64 numbers, widened by moving the bits
- **E** `faiss-068`: blocks of 1,024 numbers are decoded into arrays on the stack
- **F** `faiss-068` + `openblas-042`: blocks of 1,024 numbers, widened by moving the bits
- **G** `openblas-042`: no arrays: the bits are moved in the register, just before the multiplication

## Go straight to

- size: any: **G** (`openblas-042`). Gain over A 6.1-51x, B 2.8-24x, C 2.2-45x, D 1.29-2.3x, E 6.9-44x, F 1.56-6.7x.

## Notes

- See the path `one-halved-list-against-many` if one list is multiplied by many others.
- Not exactly the same result: within rounding: the versions with blocks add in another order.
