# Tokens with a rare value

Problem: Store the tokens of a file; a few of them need a value of their own, such as the decoded text of a name with escapes.

Search words: lexer, tokenizer, parser, side table, enum

## Versions

- **A**: every token has a field for the value and full-width positions: 48 bytes
- **B** `haproxy-050`: the fields are ordered by size and the positions have 32 bits: 32 bytes
- **C** `ppsspp-059` + `haproxy-050`: the value lies in an allocation of its own, and the token has a pointer that is mostly empty: 24 bytes
- **D** `filament-106`: a flag in the token says that its value stands in a hash map, with the position as the key: 12 bytes
- **E** `filament-106`: a negative length says that the place in a side list stands there: 12 bytes

## Go straight to

- use: memory counts (fewest bytes per token): **E** (`filament-106`). Gain over A 1.52-4.0x, B 1.01-2.7x, C 1.26-2.0x, D 1.00-1.55x.
- use: making the list; rate: up to 1 token in 20 has a value; size: a few thousand tokens: **B** (`haproxy-050`). Gain over A 1.49-1.51x, C 1.59-1.89x, D 1.86-2.8x, E 1.12-1.23x.
- use: making the list; rate: half of the tokens have a value: **B** (`haproxy-050`). Gain over A 1.42-2.0x, C 6.9-9.8x, D 9.6-16x, E 3.0-4.5x.
- use: reading; size: a few thousand tokens, any number in their order, or several million at random: **A**. Gain over B 0.80-1.20x, C 0.83-1.41x, D 0.89-3.1x, E 0.91-1.36x. Slower than B in "5000 tokens, 50% with a value, reading in order" (compiled for plain x86-64), C in "5000 tokens, 50% with a value, reading in order" (compiled for plain x86-64), D in "500000 tokens, 0.1% with a value, reading in order" (compiled with AVX-512).
- use: making the list; rate: up to 1 token in 20 has a value; size: some hundred thousand tokens: **E** (`filament-106`). Gain over A 1.68-2.7x, B 1.01-1.47x, C 1.52-1.81x, D 1.59-2.5x.
- Anything else: **B** (`haproxy-050`), the best over all measured cases without special needs. Gain over A 0.84-2.0x. Slower than A in "4000000 tokens, 0.1% with a value, reading at random" (compiled with AVX-512).

## Notes

- 32-bit positions hold files of up to 4 GB, and the signed length of E tokens of up to 2 GB.
- In E a token with a value no longer holds its end: it stands in the side list.
- D looks into the hash map for each value. In half a million tokens of which half have a value it took about three times as long as the others to read in order.
- The memory of C counts 32 bytes for each allocation of a value. That number is assumed, not measured.
