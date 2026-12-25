# Reach along the lines of a board

Problem: Find the squares that a piece reaches along its lines on a board of 8 x 8, up to and with the first obstacle in each direction; the obstacles are the bits of a word.

Search words: bitboard, magic, pext, sliding attack, rook

## Versions

- **A**: square by square in each direction until an obstacle or the edge
- **B** `aeron-070`: a stored ray for each direction; a bit scan finds the first obstacle on it, and the ray behind it is taken away
- **C** `simdjson-045`: obstacles minus the piece: the borrow runs up to the first obstacle; for the other direction all bits are reversed, and reversed back
- **D** `simdjson-045`: the same, but only the order of the bytes is turned round; the row of the piece comes from a small table
- **E** `stockfish-052`: the obstacles on the lines times a stored number; the top bits are the place in a table of answers; mask, number, shift and offset in four arrays
- **F** `stockfish-052` + `mold-053`: the same with these four in one record for each square
- **G** `ispc-072` + `mesen2-002`: row, then column, each gathered into 6 bits by a multiplication, then two small tables; straight lines only
- **H** `ppsspp-186`: an instruction gathers the obstacle bits under the mask of the square; they are the place in a table of answers. Needs BMI2.

## Go straight to

- use: many questions that do not wait for each other: **H** (`ppsspp-186`). Gain over A 17-31x, B 1.91-3.2x, C 2.3-5.4x, D 1.28-2.2x, E 1.30-1.50x, F 1.15-1.52x, G 1.37-1.75x.
  - On a processor without BMI2: **E** (`stockfish-052`). Gain over A 13-21x, B 1.47-2.2x, C 1.76-3.6x, D 0.98-1.48x, F 0.86-1.01x, G 1.05-1.22x. Slower than F in "straight, 30% obstacles, one after the other" (compiled with AVX-512).
- use: each question needs the answer of the one before: **D** (`simdjson-045`). Gain over A 5.7-6.9x, B 1.48-1.54x, C 1.88-3.0x, E 1.35-2.5x, F 1.32-2.1x, G 1.05-1.06x, H 1.16-2.3x.
- Anything else: **D** (`simdjson-045`), the best over all measured cases without special needs. Gain over A 5.7-19x.

## Notes

- See the path `bits-under-a-mask-from-outside` if only the gathering of the bits is the question.
- See the path `bits-in-another-fixed-order` if the bits of a word only have to change places by a fixed plan.
- The gather instruction is very slow on AMD processors before Zen 3: ask for the model, not only for BMI2.
- The tables of answers take hundreds of KB for straight lines; if other work fills the caches, the ways without a large table lose nothing.
