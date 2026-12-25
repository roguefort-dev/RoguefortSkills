# Position limited by a real number

Problem: Work out a read position, start plus offset, not below zero and not above a limit that is a real number.

Search words: clamp, nan, bounds check, floating point

## Versions

- **A**: the position is turned into a float, compared with the limit and turned back, without a test of the range. Not if positions can go beyond 16,777,216 and the limit is a 32-bit float.
- **B**: the same, but the way back tests the range, as the normal conversion of Rust does. Not if positions can go beyond 16,777,216 and the limit is a 32-bit float.
- **C** `luajit-079`: the limit is turned into a whole number once, and everything stays in whole numbers
- **D** `luajit-079` + `luajit-077`: the same without the lower limit. Not if start plus offset can be below zero.

## Go straight to

- shape: the limit is a 32-bit float; use: a list of positions: **C** (`luajit-079`). Gain over A 0.91-0.99x, B 4.9-16x, D 0.75-1.01x. Slower than D in "1048576 positions, 32-bit float, start beyond all offsets" (compiled for plain x86-64).
- shape: the limit is a 64-bit float; use: a list of positions: **C** (`luajit-079`). Gain over A 2.1-3.0x.
- use: each position depends on the sample that was read at the last one: **C** (`luajit-079`). Gain over A 2.0-5.4x.
- Anything else: **C** (`luajit-079`), the best over all measured cases without special needs. Gain over A 0.91-5.4x.

## Notes

- See the path `positions-by-a-broken-step` if the positions grow by a broken step.
- In lists with a 32-bit float the whole-number limit was a little slower, but it has no largest position. It is the better choice wherever the times are close.
- A limit that is NaN: the float comparison ignores it, while the whole-number limit becomes zero. Test for it once in front of the loop. An infinite or very large limit needs a conversion that stops at the largest whole number, as in Rust; the plain conversion of C is undefined there.
- Without a test of the range the way back is only allowed if the limit fits into a whole number of 32 bits.
