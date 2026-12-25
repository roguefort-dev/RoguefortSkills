# Vectors of almost length one

Problem: Bring directions that have drifted a little back to length 1.

Search words: renormalize, newton, reciprocal square root, quaternion

## Versions

- **A**: each vector is divided by its length
- **B** `ffx-019`: one over the root is guessed from the bits of the float and corrected by one step. Not exact.
- **C** `wgn-010`: the vector is multiplied by `(3 - q) / 2`, where q is its squared length. Not if a length can be off by more than about 1 in 100.
- **D** `wgn-010`: the same with two constants that were fitted to the known range of q. Not if a length can be off by more than about 1 in 100.

## Go straight to

- size: 1,000 vectors in the cache, or one vector that is turned again and again; rate: lengths off by up to 1 in 100: **C** (`wgn-010`). Gain over A 1.62-2.2x, B 1.26-1.54x, D 0.99-1.02x.
  - If a length can be off by more than about 1 in 100: **B** (`ffx-019`). Gain over A 1.10-1.51x.
    - If the result must be exact: **A**.
- size: a million vectors; rate: lengths off by up to 1 in 100: **C** (`wgn-010`). Gain over A 1.11-2.2x, B 0.96-1.56x, D 1.00x.
  - If a length can be off by more than about 1 in 100: **B** (`ffx-019`). Gain over A 1.16-1.44x.
    - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `one-over-the-root-of-many-numbers` if the numbers can have any size.
- Lengths off by 1 in 10,000: the straight line was as exact as the division. Off by 1 in 100: wrong by up to 0.15 thousandths, and half of that with fitted constants. The guess from the bits is wrong by up to 1.7 thousandths with every drift.
- A vector of length 0 has no direction: test for it first where it can occur.
- One vector that was turned 1,000 times and never brought back had drifted by less than a hundred thousandth. To bring it back after each turn is seldom needed.
- Not exactly the same result: within an error that depends on the drift; the notes name it.
