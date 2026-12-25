# List read in pieces

Problem: Read the elements of a long list that may lie in one block or in several.

Search words: chunked, deque, contiguous

## Versions

- **A**: one block
- **B** `onetbb-026`: blocks that double in size, read block after block with an inner loop
- **C** `onetbb-026`: the same blocks; for each index a count of leading zeros finds the block
- **D** `entt-051`: pages of 1,024 elements, read page after page with an inner loop
- **E** `entt-051`: the same pages; for each index a shift and a mask find page and place
- **F** `onetbb-026`: single elements from blocks that double in size
- **G** `entt-051`: single elements from pages of 1,024 elements

## Go straight to

- order: from the first to the last: **A**. Gain over B 0.87-1.98x, C 0.96-15x, D 0.63-2.0x, E 1.24-11x. Slower than B in "100 elements of 8 bytes: read in order" (compiled with AVX-512), D in "100 elements of 8 bytes: read in order" (compiled with AVX-512).
- order: at random: **A**. Gain over F 1.70-11x, G 1.17-2.8x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `list-filled-by-appending` if the time to fill the list counts more, or the elements must keep their addresses.
- If elements must keep their addresses while the list grows, one block is only possible with a known largest length.
- Where only one word of each 64-byte element is read, a compiler can make an AVX-512 loop for one block that takes twice as long as one element after the other; look at the machine code.
