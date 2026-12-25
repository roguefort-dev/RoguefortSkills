# Pieces needed for a curve

Problem: Work out into how many straight pieces a curve must be cut: the fourth root of an error measure, rounded up, or 0 if it is within the limit.

Search words: square root, logarithm, bezier, tessellation, stroke

## Versions

- **A**: two square roots, then the comparison with the limit
- **B** `liquiddsp-047` + `ppsspp-187`: the measure is compared with the fourth power of the limit; the roots stand in the branch behind it
- **C** `liquiddsp-047`: the same comparison, but the roots are in a function that is not inlined
- **D** `liquiddsp-047` + `ffx-020`: the same comparison; the root is guessed by a shift of the bits of the number and corrected in a loop
- **E** `liquiddsp-047`: the same comparison; the answer is searched by halving in a table of 256 fourth powers

## Go straight to

- hits: about 1 curve in 100 is above the limit: **C** (`liquiddsp-047`). Gain over A 1.27-1.95x, B 1.27-1.93x, D 1.02-1.08x, E 1.07-3.2x.
- hits: half of the curves or more are above the limit: **A**. Gain over B 0.99-1.00x, C 1.00-4.7x, D 1.32-10x, E 2.3-3.3x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Compilers compute the roots of B before the test, since a root has no side effects, so B becomes A. Only a call that is not inlined keeps them behind the branch.
- Very near to a whole answer or to the limit the versions can differ because of rounding.
- D takes longer the larger the answer is, and never ends for an infinite measure; E holds answers up to 255. Test for infinity and "not a number" first.
