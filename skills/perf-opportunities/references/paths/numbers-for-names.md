# Numbers for names

Problem: Give each name in a long list a number, so that equal names get equal numbers.

Search words: intern, symbol, join

## Versions

- **A**: a hash table that holds a copy of every name, and new names get the next number
- **B** `envoy-079`: the table is made once from all names, and is only read. Not if the names are not known before.
- **C** `postgresql-084`: a table with 32 bits of the hash and the place of the first name; the names are compared only if these bits are equal. Not if the names are freed or changed while the table is in use.
- **D** `haproxy-008`: no table: the 64-bit hash of the name is its number. Not exact.
- **E** `haproxy-008`: the same, with a seed that is chosen at the start. Not exact.

## Go straight to

- size: about 1,000 different names: **D** (`haproxy-008`). Gain over A 2.9-3.1x, B 2.7-3.0x, C 3.6-3.9x, E 1.00-1.01x.
  - If the result must be exact:
    - Compiled for plain x86-64: **A**. Gain over B 0.96x, C 1.26x.
    - Compiled with AVX-512 allowed: **B** (`envoy-079`). Gain over A 1.11x, C 1.36x.
      - If the names are not known before: **A**. Gain over C 1.22x.
- size: about 200,000 different names: **D** (`haproxy-008`). Gain over A 16-17x, B 7.0-7.7x, C 5.7-6.2x, E 1.00-1.01x.
  - If the result must be exact: **C** (`postgresql-084`). Gain over A 2.8x, B 1.23-1.24x.
    - If the names are freed or changed while the table is in use: **B** (`envoy-079`). Gain over A 2.2-2.3x.
      - If the names are not known before: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `same-name-in-a-short-list` for what the numbers gain in a search.
- In D and E two different names can get the same number. By chance this is very rare, but without a secret seed and a hash made for that, an attacker can bring it about.
- The numbers of E change with the seed. Do not store them.
- The table of C starts small here and doubles when it is half full, as it must never become full. If the number of different names is known, make it in the final size at once: with 200,000 names it then took 19 ns instead of 27 ns for each name.
- Not exactly the same result: within the choice of the numbers: only the first two versions count up from zero.
