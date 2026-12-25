# Tokens and comments in order

Problem: Join two lists that are already sorted by position, such as the tokens and the comments of a file, into one sorted list.

Search words: two pointers, lexer

## Versions

- **A**: the lists are joined end to end and sorted with a stable sort
- **B**: the same with an unstable sort
- **C** `kafka-011`: for each entry of the shorter list the entries of the longer one before it are copied one by one
- **D** `kafka-011`: the same, but the end of each run is searched with steps that double, and the run is copied as a block
- **E** `kafka-011`: two positions; one comparison for each entry says which list gives the next one
- **F** `kafka-011`: the same, but the result of the comparison picks the entry and moves the positions without a branch
- **G** `lmdb-004`: the longer list is copied to the new place, then both are merged there from the back
- **H** `lmdb-004`: the shorter list is merged into the longer one from the back, in its own memory. Not if the longer list must stay as it is, or has no spare room for the other one behind it.

## Go straight to

- rate: one entry in 100 to 200 comes from the shorter list; size: up to about 10,000 entries: **D** (`kafka-011`). Gain over A 3.7-6.7x, B 9.3-21x, C 1.16-1.68x, E 1.25-1.83x, F 2.4-4.2x, G 1.42-2.5x.
- rate: one entry in 200 comes from the shorter list; size: about a million entries: **C** (`kafka-011`). Gain over A 4.3-4.5x, B 19x, D 1.26-1.29x, E 1.06-1.17x, F 2.4-2.5x, G 2.2-2.3x.
- rate: one entry in six comes from the shorter list, or it is empty, or it lies wholly before the longer one: **C** (`kafka-011`). Gain over A 1.50-8.2x, B 1.51-21x, D 0.97-2.8x, E 1.00-1.32x, F 0.97-2.5x, G 0.95-2.7x.
- rate: both lists are equally long and mixed at random: **F** (`kafka-011`). Gain over A 1.47-3.2x, B 3.9-11x, C 1.69-1.98x, D 2.4-2.5x, E 1.86-2.1x, G 1.85-2.2x.
- use: the longer list has room behind it and is not needed afterwards: **C** (`kafka-011`). Gain over A 0.79-6.6x, H 0.86-2.1x. Slower than A in "10000 tokens, as many comments, token list has room and is not kept" (compiled for plain x86-64), H in "100 tokens, 1 comment for 200, token list has room and is not kept" (compiled for plain x86-64).
- Anything else: **C** (`kafka-011`), the best over all measured cases without special needs. Gain over A 0.79-8.2x. Slower than A in "10000 tokens, as many comments, token list has room and is not kept" (compiled for plain x86-64).

## Notes

- In the last case only A, C and H were measured. C makes a new list there.
- No two entries had the same position here. If that can happen, A, G and H put the entry of the longer list first, C to F the one of the shorter list, and B either of them. Turn the comparison round if you need the other order.
- The stable sort of the Rust library finds sorted runs and merges them. Another sort can take much longer on such a list.
- Not exactly the same result: within the order of a token and a comment at the same position.
