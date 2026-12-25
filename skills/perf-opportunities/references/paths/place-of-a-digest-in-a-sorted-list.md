# Place of a digest in a sorted list

Problem: Find the place of an id of 20 bytes in a sorted list, or learn that it is not there.

Search words: interpolation search, fanout table, git, sha

## Versions

- **A**: the whole list is searched by halving
- **B** `rocksdb-014`: the place is guessed from the value and the range that is left. Not if the first bytes of the ids are not spread evenly, as they are in a hash value.
- **C** `nginx-009`: a table of 256 entries gives the range for the first byte, which is then halved
- **D** `nginx-009` + `rocksdb-014`: the table of the first byte, then guesses. Not if the first bytes of the ids are not spread evenly, as they are in a hash value.
- **E** `nginx-009`: a table for so many first bits that about 8 ids share an entry, then halving. Not if the first bytes of the ids are not spread evenly, as they are in a hash value.
- **F** `nginx-009` + `folly-044`: the table of the first byte, then halving without a branch
- **G** `nginx-009` + `highway-089`: the table of the first byte, then halving in a list that holds only 4 bytes of each id
- **H** `croaring-044`: 8 ids are searched in step, without a branch. Not if ids are asked one at a time.
- **I** `nginx-009` + `jemalloc-006`: a small table of the last answers is asked first, then the table of the first byte and halving. Not if the list changes between questions.
- **J** `nginx-009` + `jemalloc-006`: the same with a short list behind the small table. Not if the list changes between questions.

## Go straight to

- size: a few thousand ids; hits: every id is asked equally often: **F** (`nginx-009` + `folly-044`). Gain over A 8.2-8.4x, B 5.5-5.6x, C 2.7-2.8x, D 3.3x, E 2.2-2.3x, G 2.2x, H 1.09x, I 3.0x, J 4.1-4.3x.
- size: a few thousand ids; hits: 1 id in 100 gets most questions: **I** (`nginx-009` + `jemalloc-006`). Gain over A 7.4x, B 6.4-6.5x, C 2.9x, D 4.1-4.2x, E 2.4-2.6x, F 1.31-1.36x, G 2.3-2.4x, H 1.28-1.31x, J 1.15-1.19x.
  - If the list changes between questions: **F** (`nginx-009` + `folly-044`). Gain over A 5.4-5.6x, B 4.8-4.9x, C 2.1-2.2x, D 3.1-3.2x, E 1.87-1.89x, G 1.74x, H 0.96-0.98x.
- size: hundreds of thousands of ids: **H** (`croaring-044`). Gain over A 5.7-6.6x, B 3.3-4.0x, C 3.6-4.0x, D 2.6-3.1x, E 1.26-1.50x, F 1.47-1.67x, G 2.2-2.4x, I 1.56-4.1x, J 1.75-4.6x.
  - If ids are asked one at a time: **E** (`nginx-009`). Gain over A 4.3-5.0x, B 2.6-3.0x, C 2.6-3.0x, D 2.1-2.3x, F 1.11-1.23x, G 1.57-1.81x, I 1.24-3.1x, J 1.39-3.5x.
    - If the first bytes of the ids are not spread evenly, as they are in a hash value: **F** (`nginx-009` + `folly-044`). Gain over A 3.9-4.2x, C 2.4-2.6x, G 1.38-1.57x, I 1.07-2.5x, J 1.19-2.8x.
- size: millions of ids: **E** (`nginx-009`). Gain over A 5.3-6.9x, B 3.7-4.4x, C 4.2-5.1x, D 3.0-3.5x, F 3.4-3.6x, G 1.66-2.4x, H 1.41-1.78x, I 2.6-4.4x, J 2.7-4.7x.
  - If the first bytes of the ids are not spread evenly, as they are in a hash value: **H** (`croaring-044`). Gain over A 3.7-3.9x, C 2.9-3.1x, F 1.97-2.6x, G 1.17-1.35x, I 1.45-3.1x, J 1.52-3.3x.
    - If ids are asked one at a time: **G** (`nginx-009` + `highway-089`). Gain over A 2.9-3.2x, C 2.1-2.6x, F 1.47-2.2x, I 1.09-2.6x, J 1.14-2.8x.
- Anything else: **F** (`nginx-009` + `folly-044`), the best over all measured cases without special needs. Gain over A 1.47-8.4x.

## Notes

- Compilers turn a choice written with `if` back into a branch; use the function of the library for a choice without a branch, and look at the machine code.
- The list of G takes 4 bytes for each id, the table of E half a byte to one byte.
- Nearly all ids that were asked for stood in the list. I and J keep no answer for an id that is not there.
