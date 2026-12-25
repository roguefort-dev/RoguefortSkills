# Code under any of several prefixes

Problem: Find the codes in a list that begin with one of several bit prefixes.

Search words: longest prefix, bitmask, routing, trie

## Versions

- **A**: bit by bit against each prefix
- **B** `questdb-065`: each prefix as mask and value; every pair is tested against eight codes at once
- **C** `questdb-065`: mask and value, one code at a time, until one fits
- **D** `varnish-012`: the prefixes as sorted ranges, overlapping and adjacent ones joined; binary search
- **E** `nginx-009` + `varnish-012`: the same ranges, and a table by the top 12 bits of the code that gives the first range to look at
- **F** `nginx-009`: a tree with one bit of the code for each level

## Go straight to

- size: 1 to 4 prefixes: **C** (`questdb-065`). Gain over A 2.8-11x, B 0.90-1.48x, D 1.06-2.1x, E 1.03-1.79x, F 3.4-11x. Slower than B in "10000 codes, 4 prefixes, all codes near one" (compiled for plain x86-64).
- size: about 16 prefixes: **E** (`nginx-009` + `varnish-012`). Gain over A 6.0-26x, B 1.39-1.73x, C 1.27-1.58x, D 1.63-1.95x, F 4.1-7.2x.
- size: about 100 prefixes or more: **E** (`nginx-009` + `varnish-012`). Gain over A 24-1045x, B 3.0-60x, C 4.1-39x, D 2.4-3.1x, F 5.5-7.5x.
- Anything else: **E** (`nginx-009` + `varnish-012`), the best over all measured cases without special needs. Gain over A 1.70-1045x.

## Notes

- See the path `value-of-the-longest-matching-prefix` if the value of the longest prefix is wanted.
- With codes of the full 64 bits the end of the last range does not fit into 64 bits: store the last code of a range instead.
- The table by the top bits gains as long as the ranges do not all lie under the same top bits; else take other bits.
- An empty prefix fits every code. The tree of F needs a test of its own for it.
