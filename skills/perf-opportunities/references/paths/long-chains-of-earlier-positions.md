# Long chains of earlier positions

Problem: Walk through the earlier positions with the same hash, as a match finder of a compressor does.

Search words: linked list, distance, hash chain

## Versions

- **A**: a link is the absolute position of the one before, in 32 bits
- **B** `lz4-049`: a link is the distance to the one before, in 16 bits. Not if a match may lie 64 KB back or more.
- **C** `libdeflate-068`: a link holds the next four positions, 16 bits each, in one word of 64 bits. Not if a match may lie 64 KB back or more. Takes more memory.

## Go straight to

- size: at most 16 links are followed, or the text is short, or it is full of long repeats: **A**. Gain over B 1.00-1.31x, C 0.93-1.49x.
- size: up to 128 links are followed in hundreds of kilobytes of ordinary text: **C** (`libdeflate-068`). Gain over A 1.21-1.22x, B 1.27x.
  - If a match may lie 64 KB back or more: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `matches-from-chains-in-order` if a whole batch of keys is looked up in chains.
- B never saved time here; it halves the memory of the links. All tables fitted into the cache, those of A too.
- The time holds the entering of each position too. C pays there: it reads the link of the old head and writes a longer one.
