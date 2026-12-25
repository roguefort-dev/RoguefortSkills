# Numbers below a bound from a byte stream

Problem: Draw 256 numbers below a bound from the byte stream of a hash (Keccak) with a public seed: numbers that are too large are thrown away.

Search words: rejection sampling, kyber, compress store, shake

## Versions

- **A**: three bytes are asked from the generator for each step, and it makes the next block as soon as one is used up
- **B** `ppsspp-116`: the same, but the next block is made only when a byte of it is asked for
- **C** `sqlite-053`: a whole block is fetched, and the numbers are read from it three bytes at a time. Not if someone else goes on reading the stream behind the last number.
- **D** `sqlite-053` + `mgba-231`: the same, but 8 bytes are loaded at once and give two or four numbers by shifts. Not if someone else goes on reading the stream behind the last number.
- **E** `sqlite-053` + `highway-028` + `duckstation-301`: whole blocks; each number is always stored, and the place moves on only if it is below the bound. Not if someone else goes on reading the stream behind the last number.
- **F** `sqlite-053` + `mgba-231` + `highway-028`: whole blocks, 8 bytes at once, and each number is always stored. Not if someone else goes on reading the stream behind the last number.
- **G** `sqlite-053` + `meshopt-070`: whole blocks; four or eight numbers are compared in a vector, and the result picks a shuffle that moves the good ones to the front. Not if someone else goes on reading the stream behind the last number. Not on a processor without SSE4.1.

## Go straight to

- hits: about 4 of 5 numbers are good (12 bits below 3,329): **G** (`sqlite-053` + `meshopt-070`). Gain over A 2.0-10x, B 2.0-9.8x, C 1.41-4.7x, D 1.34-3.8x, E 1.08-1.90x, F 1.07-1.69x.
  - If someone else goes on reading the stream behind the last number: **A**. Gain over B 0.98-0.99x.
- hits: nearly all numbers are good (23 bits below 8,380,417):
  - Compiled for plain x86-64: **D** (`sqlite-053` + `mgba-231`). Gain over A 1.68-6.2x, B 1.68-6.5x, C 1.08-1.56x, E 1.04-1.22x, F 1.01-1.08x, G 0.92-1.04x.
    - If someone else goes on reading the stream behind the last number: **A**. Gain over B 1.00-1.04x.
  - Compiled with AVX-512 allowed: **G** (`sqlite-053` + `meshopt-070`). Gain over A 1.72-7.8x, B 1.71-7.8x, C 1.12-2.0x, D 1.00-1.24x, E 1.06-1.54x, F 1.03-1.34x.
    - If someone else goes on reading the stream behind the last number: **A**. Gain over B 0.99-1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `random-number-below-a-bound` if each number has a random word of its own.
- The time tells which numbers were thrown away. That is allowed only if the seed is public.
- E, F and G store before they test, so they must stop a few places before the end of the output.
