# Any free block number

Problem: Give out any free block number, and take numbers back in any order.

Search words: free list, allocator

## Versions

- **A** `rocksdb-002`: a bitmap; the search goes on from the word of the last number that was given out, round and round
- **B** `haproxy-012`: a stack of all free numbers: the one that came back last goes out first. Takes more memory.

## Go straight to

- size: any: **B** (`haproxy-012`). Gain over A 0.69-30x. Slower than A in "262,144 blocks, 50% free, any free number" (compiled with AVX-512).
  - If memory is tight: **A** (`rocksdb-002`).

## Notes

- See the path `allocate-block-number` if it must be the lowest free number.
- See the path `any-entry-taken-until-none-is-left` if the entries are only taken out until the table is empty.
- The stack needs a whole number for each free block, the bitmap one bit.
- When all blocks are taken, A as measured searches for ever: count the free ones.
- The stack gives out a number again at once and finds no double release; a bitmap can test the bit.
- Not exactly the same result: within the choice of the number: every version gives a free one, but not the same one.
