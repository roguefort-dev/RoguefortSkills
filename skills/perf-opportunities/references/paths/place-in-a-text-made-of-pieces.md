# Place in a text made of pieces

Problem: Input lies in many pieces; after a token the reader wants its place as piece and offset.

Search words: rope, input buffer, cursor

## Versions

- **A**: the lengths are taken off one after the other, from the first piece on
- **B** `duckdb-022`: the sums of the lengths are kept, and the piece is found by halving. Not if pieces are added, cut or joined while places are asked.
- **C** `duckdb-022` + `pebble-012`: the same sums, but the search starts at the piece found last and looks at a few pieces before it halves. Not if pieces are added, cut or joined while places are asked.
- **D** `folly-151`: piece and offset are kept and moved with every token

## Go straight to

- size: one piece: **A**. Gain over B 1.02-1.41x, C 1.02-1.25x, D 1.27-1.99x.
- size: 10 pieces or more; use: short tokens, the place is asked after each one: **D** (`folly-151`). Gain over A 1.50-959x, B 2.5-9.9x, C 1.00-1.87x.
- size: 10 pieces or more; use: short tokens, the place is asked after every 50th: **C** (`duckdb-022` + `pebble-012`). Gain over A 1.34-57x, B 1.16-1.90x, D 1.77-2.5x.
  - If pieces are added, cut or joined while places are asked: **D** (`folly-151`). Gain over A 0.54-33x. Slower than A in "10 pieces, short tokens, place asked for each 50th" (compiled for plain x86-64).
- size: 10 to a few hundred pieces; shape: pieces of about the same length; use: tokens longer than a piece: **B** (`duckdb-022`). Gain over A 1.80-5.6x, C 1.40-2.4x, D 1.10-2.2x.
  - If pieces are added, cut or joined while places are asked: **D** (`folly-151`). Gain over A 0.81-5.1x. Slower than A in "10 pieces, long tokens" (compiled for plain x86-64).
- shape: pieces of very uneven length, or thousands of pieces; use: tokens longer than a piece: **D** (`folly-151`). Gain over A 10-55x, B 1.50-1.98x, C 0.92-1.65x.
- Anything else: **D** (`folly-151`), the best over all measured cases without special needs. Gain over A 0.50-959x. Slower than A in "1 pieces, short tokens, place asked for each 50th" (compiled with AVX-512).

## Notes

- The sums take 8 bytes for each piece.
- The time of A grows with the distance from the start, so its gain depends on where in the text the reader is.
