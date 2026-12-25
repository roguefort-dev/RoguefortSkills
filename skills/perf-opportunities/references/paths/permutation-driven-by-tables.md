# Permutation driven by tables

Problem: Run the rounds of a permutation of 25 words, where each word goes to another place and is turned by its own number of bits.

Search words: keccak, sha3, in-place, lane

## Versions

- **A**: loops read the place and the turn of each word from tables in memory
- **B**: the same loops, but the tables are constants that the compiler can see
- **C** `liquiddsp-044`: the steps are written out one by one, with places and turns as numbers in the code
- **D** `liquiddsp-044`: one whole round is written out from one array into a second one
- **E** `liquiddsp-044` + `flycast-020`: the rounds are written out as well, with the round numbers in the code

## Go straight to

- size: any: **D** (`liquiddsp-044`). Gain over A 2.2-3.5x, B 1.03-1.09x, C 1.07-1.94x, E 0.94-1.13x.

## Notes

- C wrote every word in place; with AVX-512 the compiler turned this one form into vectors with much moving between lanes. Look at the machine code, or keep D.
- B is nearly as fast as D and much shorter; let the compiler see the tables before you write a round out.
