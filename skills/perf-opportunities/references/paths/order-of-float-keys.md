# Order of float keys

Problem: Give the numbers of the items of a list in the order of a 32-bit float key.

Search words: radix sort, argsort, depth sort

## Versions

- **A**: records of 32 bytes are sorted by a stable comparison of their keys
- **B** `haproxy-050`: the same with records of 16 bytes, whose fields are only as wide as needed
- **C**: a list of indices is sorted, and the comparison reads the keys through them
- **D** `highway-006`: key (as an ordered whole number) and index are packed into one 64-bit word, and the words are sorted
- **E** `meshopt-015`: four passes by one byte of the key each, over records of 16 bytes
- **F** `meshopt-015` + `highway-006`: four passes by one byte over words of key and index
- **G** `tigerbeetle-005` + `meshopt-015` + `highway-006`: three passes by 11 bits over words of key and index; a pass in which all digits are equal is left out
- **H** `onetbb-006` + `tigerbeetle-005` + `meshopt-015` + `highway-006`: first a test whether the list is sorted, else the three passes
- **I** `meshopt-015`: three passes by 10 bits over a list of indices; the two lowest bits of the key are left out. Not if items whose keys differ by less than a millionth must stand in the right order.
- **J** `meshopt-015` + `meshopt-081`: the same, and each pass first copies its digits to an array of 16-bit numbers. Not if items whose keys differ by less than a millionth must stand in the right order.
- **K** `meshopt-014`: one pass by the exponent and four bits of the fraction. Not exact.

## Go straight to

- size: about 50 items: **D** (`highway-006`). Gain over A 1.49-5.8x, B 1.50-5.4x, C 2.3-6.9x, E 2.4-9.2x, F 3.3-9.8x, G 8.9-30x, H 8.8-14x, I 5.1-13x, J 4.8-12x, K 3.5-8.8x.
- size: about 500 items; shape: no key is negative: **K** (`meshopt-014`). Gain over A 2.5-11x, B 2.5-8.8x, C 4.1-11x, D 1.32-2.7x, E 1.80-3.4x, F 1.41-2.3x, G 2.0-3.2x, H 2.1-3.1x, I 1.81-2.6x, J 1.56-2.2x.
  - If the result must be exact: **F** (`meshopt-015` + `highway-006`). Gain over A 1.52-5.4x, B 1.42-4.7x, C 2.4-6.4x, D 0.79-1.66x, E 1.27-1.70x, G 1.24-1.67x, H 1.26-1.60x, I 1.04-1.56x, J 0.91-1.37x. Slower than D in "500 items, nearly sorted (ns)" (compiled for plain x86-64).
- size: about 500 items; shape: keys of both signs:
  - Compiled for plain x86-64: **F** (`meshopt-015` + `highway-006`). Gain over A 5.1x, B 4.2x, C 5.2x, D 1.35x, E 1.57x, G 1.54x, H 1.52x, I 1.18x, J 1.03x.
  - Compiled with AVX-512 allowed: **J** (`meshopt-015` + `meshopt-081`). Gain over A 5.1x, B 4.4x, C 5.6x, D 1.35x, E 1.70x, F 1.15x, G 1.37x, H 1.37x, I 1.20x.
    - If items whose keys differ by less than a millionth must stand in the right order: **F** (`meshopt-015` + `highway-006`). Gain over A 4.5x, B 3.9x, C 4.9x, D 1.18x, E 1.48x, G 1.20x, H 1.19x.
- size: 50,000 items or more; shape: no key is negative: **K** (`meshopt-014`). Gain over A 9.5-36x, B 4.8-29x, C 15-30x, D 5.6-7.9x, E 3.3-6.8x, F 1.88-3.6x, G 1.97-3.3x, H 1.97-3.3x, I 3.1-5.4x, J 2.6-4.7x.
  - If the result must be exact: **G** (`tigerbeetle-005` + `meshopt-015` + `highway-006`). Gain over A 3.9-13x, B 1.98-9.7x, C 6.9-12x, D 2.4-3.2x, E 1.36-2.6x, F 0.77-1.48x, H 0.98-1.00x, I 1.29-1.70x, J 1.09-1.46x. Slower than F in "50000 items, 16 different values (ns)" (compiled with AVX-512).
- size: 50,000 items or more; shape: keys of both signs: **G** (`tigerbeetle-005` + `meshopt-015` + `highway-006`). Gain over A 12-13x, B 8.9-9.6x, C 11-12x, D 3.0-3.2x, E 2.5-2.7x, F 1.25-1.27x, H 0.99-1.01x, I 1.66-1.69x, J 1.33-1.40x.
- order: the list is usually sorted already: **H** (`onetbb-006` + `tigerbeetle-005` + `meshopt-015` + `highway-006`). Gain over A 2.2-4.7x, B 1.69-2.8x, C 1.99-3.6x, D 1.29-1.99x, E 22-26x, F 15-28x, G 10-85x, I 16-35x, J 13-33x, K 3.7-24x.
- Anything else: **D** (`highway-006`), the best over all measured cases without special needs. Gain over A 1.41-5.8x.

## Notes

- See the path `order-of-64-bit-keys` if the keys have 64 bits.
- See the path `radix-sort-row-numbers` if the keys are whole numbers.
- NaN must be sorted out first. As whole numbers -0 comes before +0, so add 0.0 to each key first if both must count as equal.
- K takes keys from zero on only. Its order is off by up to about 6 percent of the key.
- The table of K in the measurement ends at keys of about 8 billion: all larger ones share the last place and stay in no order, and -0 lands there too. For larger keys give it 4,096 rows, and add 0.0 to each key first.
- At about 500 keys F and J are equally good: which one is ahead changes between lists for which both do the same steps.
